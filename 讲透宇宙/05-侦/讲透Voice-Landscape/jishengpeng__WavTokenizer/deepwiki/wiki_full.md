# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

WavTokenizer is an efficient acoustic discrete codec tokenizer designed for representing speech, music, and audio with a low token rate (approximately 40-75 tokens per second). It captures rich semantic information while maintaining strong audio reconstruction capabilities, making it ideal for audio language modeling applications such as systems like GPT-4o. This document provides an introduction to the WavTokenizer system, its architecture, available models, and primary capabilities.

For detailed information about the system architecture and components, see [System Architecture](#2). For usage instructions, refer to [Usage Guide](#3).

Sources: [README.md:1-14]()

## Key Features and Capabilities

WavTokenizer offers several notable features:

- **Low Token Rate**: Represents audio with only 40-75 tokens per second while preserving quality
- **High-Quality Reconstruction**: Produces high-fidelity reconstructed audio from the tokenized representation
- **Rich Semantic Information**: Preserves semantic content needed for language model processing
- **Multi-Domain Support**: Works effectively across speech, music, and general audio domains
- **Configurable Models**: Available in small, medium, and large variants optimized for different use cases
- **Open Source**: All models are open-sourced with MIT license

```mermaid
graph TD
    subgraph "WavTokenizer System Overview"
        A["Raw Audio Input"] --> B["Encoder Process"]
        B --> C["Discrete Codes"]
        B --> D["Audio Features"]
        C --> E["codes_to_features"]
        E --> F["Decoder Process"]
        D --> F
        F --> G["Reconstructed Audio"]
    end
```

Sources: [README.md:11-15]()

## System Architecture

WavTokenizer follows an encoder-decoder architecture with discrete quantization:

```mermaid
classDiagram
    class WavTokenizer {
        +from_pretrained0802(config_path, model_path)
        +encode_infer(wav, bandwidth_id)
        +decode(features, bandwidth_id)
        +codes_to_features(audio_tokens)
    }
    
    class EncoderProcess {
        +Convert audio to features
        +Generate discrete codes
    }
    
    class DecoderProcess {
        +Process features
        +Reconstruct audio
    }
    
    class DiscreteRepresentation {
        +Low token rate (40-75 tokens/s)
        +Vector quantized bins
    }
    
    WavTokenizer --> EncoderProcess
    WavTokenizer --> DecoderProcess
    EncoderProcess --> DiscreteRepresentation
    DiscreteRepresentation --> DecoderProcess
```

The system operates through the following key processes:
1. **Encoding**: Raw audio is processed to extract features and convert them to discrete codes
2. **Tokenization**: Features are quantized into a compact token representation (40-75 tokens per second)
3. **Decoding**: Either directly from features or from discrete codes (via codes_to_features) to reconstruct the audio

Sources: [README.md:48-112]()

## Model Variants and Applications

WavTokenizer is available in multiple model configurations to address different requirements:

| Model Name | Token Rate | Primary Domain | Training Data |
|------------|------------|----------------|---------------|
| WavTokenizer-small | 40-75 tokens/s | Speech | LibriTTS |
| WavTokenizer-medium | 75 tokens/s | Speech, Audio, Music | 10,000 Hours |
| WavTokenizer-large | 40-75 tokens/s | Speech, Audio, Music | 80,000 Hours |

```mermaid
graph LR
    subgraph "Applications"
        A["Speech Applications"]
        B["Audio Applications"]
        C["Music Applications"]
    end
    
    subgraph "Model Variants"
        D["WavTokenizer-small-600-24k-4096<br>(40 tokens/s)"]
        E["WavTokenizer-small-320-24k-4096<br>(75 tokens/s)"]
        F["WavTokenizer-medium-320-24k-4096<br>(75 tokens/s)"]
        G["WavTokenizer-large-600-24k-4096<br>(40 tokens/s)"]
        H["WavTokenizer-large-320-24k-4096<br>(75 tokens/s)"]
    end
    
    D --> A
    E --> A
    F --> A
    F --> B
    F --> C
    G --> A
    G --> B
    G --> C
    H --> A
    H --> B
    H --> C
```

Each model variant is designed with specific token rates and domain expertise:
- **Small models**: Focused primarily on speech applications, trained on LibriTTS
- **Medium models**: Multi-domain capabilities at higher token rates (75 tokens/s)
- **Large models**: Comprehensive coverage across speech, audio, and music domains, available in both 40 and 75 tokens/s configurations

Sources: [README.md:114-123]()

## Implementation and Usage

WavTokenizer provides a simple API for encoding audio into tokens and decoding tokens back to audio:

```mermaid
sequenceDiagram
    participant User
    participant WavTokenizer
    participant AudioSystem
    
    User->>WavTokenizer: Load pretrained model
    WavTokenizer->>User: Model ready
    User->>AudioSystem: Load audio file
    AudioSystem->>User: Raw audio data
    User->>WavTokenizer: encode_infer(wav, bandwidth_id)
    WavTokenizer->>User: features, discrete_code
    
    alt Reconstruct from features
        User->>WavTokenizer: decode(features, bandwidth_id)
        WavTokenizer->>User: Reconstructed audio
    else Reconstruct from discrete codes
        User->>WavTokenizer: codes_to_features(audio_tokens)
        WavTokenizer->>User: features
        User->>WavTokenizer: decode(features, bandwidth_id)
        WavTokenizer->>User: Reconstructed audio
    end
```

The system provides three main workflows:
1. **Audio Reconstruction**: Convert raw audio to features and back
2. **Tokenization**: Extract discrete codes from audio for language model usage
3. **Audio Generation from Tokens**: Convert discrete tokens back to audio, enabling text-to-audio applications

Sources: [README.md:38-112]()

## Technical Foundation

WavTokenizer integrates several advanced techniques:

- **Vector Quantization**: Uses a 4096-bin vector quantizer with 200 k-means clusters
- **Multi-level Architecture**: Features extraction, backbone processing, and reconstruction components
- **GAN-based Training**: Employs adversarial training with multiple discriminators (multi-period and multi-resolution)
- **PyTorch Lightning**: Built on a robust training pipeline with comprehensive loss functions

The system is designed to balance computational efficiency, token rate, and reconstruction quality, making it suitable for integration with large language models for audio understanding and generation.

Sources: [README.md:1-36]()

## License and Citation

WavTokenizer is released under the MIT License, making it fully open source for both academic and commercial use.

When using WavTokenizer in your research, please cite the corresponding papers as detailed in the README file.

Sources: [LICENSE:1-21](), [README.md:150-167]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [decoder/__init__.py](decoder/__init__.py)

</details>



This document outlines the system architecture of WavTokenizer, explaining the core components, their relationships, and the data flow between them. WavTokenizer is an efficient acoustic discrete codec tokenizer that represents audio at low token rates (40-75 tokens per second) while maintaining high reconstruction quality. For information about model variants, see [Model Variants](#2.2).

## Core System Design

WavTokenizer follows an encoder-decoder architecture pattern with discrete code generation capabilities. It provides two primary workflows:
1. Audio encoding to extract features and discrete codes 
2. Audio reconstruction either from features or discrete codes

```mermaid
flowchart LR
    A["Raw Audio"] --> B["Encoder"]
    B --> C["Discrete Codes"]
    B --> D["Features"]
    
    subgraph "Reconstruction Paths"
        D --> E["Decoder"] --> F["Reconstructed Audio"]
        C --> G["codes_to_features()"] --> E
    end
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
```

Sources: [README.md:74-76](), [README.md:109-111]()

## Component Architecture

The WavTokenizer system is organized around three main architectural components that work together to process audio:

```mermaid
classDiagram
    class WavTokenizer {
        +from_pretrained0802(config_path, model_path)
        +encode_infer(wav, bandwidth_id)
        +decode(features, bandwidth_id)
        +codes_to_features(audio_tokens)
    }
    
    class FeatureExtractor {
        <<interface>>
        +forward(audio)
    }
    
    class EncodecFeatures {
        -encodec_model
        -bandwidths
        -vq_bins
        +forward(audio, bandwidth_id)
    }
    
    class Backbone {
        <<interface>>
        +forward(features)
    }
    
    class VocosBackbone {
        -input_channels
        -dim
        -intermediate_dim
        -num_layers
        +forward(features)
    }
    
    class Head {
        <<interface>>
        +forward(processed_features)
    }
    
    class ISTFTHead {
        -n_fft
        -hop_length
        +forward(processed_features)
    }
    
    WavTokenizer --> FeatureExtractor: uses
    WavTokenizer --> Backbone: uses
    WavTokenizer --> Head: uses
    FeatureExtractor <|-- EncodecFeatures: implements
    Backbone <|-- VocosBackbone: implements
    Head <|-- ISTFTHead: implements
```

Sources: [decoder/__init__.py:1]()

### Component Responsibilities

1. **WavTokenizer**: Main interface class that orchestrates the entire system
   - Handles model loading through `from_pretrained0802`
   - Manages audio encoding with `encode_infer`
   - Processes audio decoding with `decode`
   - Converts discrete codes to features with `codes_to_features`

2. **Feature Extraction**: Responsible for converting raw audio into feature representations
   - Implemented by `EncodecFeatures` which leverages an underlying Encodec model
   - Processes audio based on specified bandwidth settings
   - Performs vector quantization to generate discrete codes

3. **Backbone**: Processes features through a neural network architecture
   - Implemented by `VocosBackbone` with configurable dimensions and layer count
   - Transforms features into a format suitable for audio reconstruction

4. **Head**: Converts processed features back to audio signals
   - Implemented by `ISTFTHead` which performs Inverse Short-Time Fourier Transform
   - Controls audio quality parameters like FFT size and hop length

## Processing Pipeline

The WavTokenizer pipeline includes two main processing paths: encoding and decoding, which can be connected in different ways depending on the application needs.

```mermaid
sequenceDiagram
    participant User
    participant WavTokenizer
    participant EncodecFeatures
    participant VocosBackbone
    participant ISTFTHead
    
    Note over User,ISTFTHead: Encoding Process
    User->>WavTokenizer: encode_infer(wav, bandwidth_id)
    WavTokenizer->>EncodecFeatures: forward(audio, bandwidth_id)
    EncodecFeatures-->>WavTokenizer: features, discrete_codes
    WavTokenizer-->>User: features, discrete_codes
    
    Note over User,ISTFTHead: Decoding from Features
    User->>WavTokenizer: decode(features, bandwidth_id)
    WavTokenizer->>VocosBackbone: forward(features)
    VocosBackbone-->>ISTFTHead: processed_features
    ISTFTHead-->>WavTokenizer: audio_output
    WavTokenizer-->>User: reconstructed_audio
    
    Note over User,ISTFTHead: Decoding from Codes
    User->>WavTokenizer: codes_to_features(audio_tokens)
    WavTokenizer-->>User: features
    User->>WavTokenizer: decode(features, bandwidth_id)
```

Sources: [README.md:74-76](), [README.md:109-111]()

## Token Rate Configuration

The WavTokenizer architecture supports different token rates, determined by the frame rate setting of the underlying encoder:

| Model Configuration | Token Rate | Primary Use Cases |
|--------------------|------------|-------------------|
| 600 frame size     | 40 tokens/s | Speech, music, and general audio |
| 320 frame size     | 75 tokens/s | Applications requiring higher temporal resolution |

The token rate determines the compression level and directly impacts both reconstruction quality and downstream application performance.

Sources: [README.md:119-123]()

## Model Loading and Initialization

The WavTokenizer model is initialized through a pre-trained model loader that handles configuration settings and model weights:

```mermaid
flowchart TB
    A["from_pretrained0802(config_path, model_path)"] --> B["Load configuration file"]
    B --> C["Initialize FeatureExtractor"]
    B --> D["Initialize Backbone"]
    B --> E["Initialize Head"]
    C & D & E --> F["Load model weights"]
    F --> G["Return initialized WavTokenizer"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
```

When loading a model, the configuration file specifies:
- Feature extractor settings (channels, bandwidths, VQ settings)
- Backbone architecture (dimensions, layers)
- Head configuration (FFT size, hop length)
- Other model-specific parameters

Sources: [README.md:66-67]()

## Core Data Flows

WavTokenizer supports three main data flows for different application scenarios:

1. **Audio Reconstruction Flow**: Direct conversion from raw audio back to reconstructed audio
   ```
   Raw Audio → encode_infer() → Features → decode() → Reconstructed Audio
   ```

2. **Discrete Code Generation Flow**: Converting audio to discrete token representation
   ```
   Raw Audio → encode_infer() → Discrete Codes
   ```

3. **Reconstruction from Codes Flow**: Rebuilding audio from discrete codes
   ```
   Discrete Codes → codes_to_features() → Features → decode() → Reconstructed Audio
   ```

These flows enable WavTokenizer to serve as both a codec for audio compression and a tokenizer for audio language modeling applications.

Sources: [README.md:50-112]()

## System Integration Points

WavTokenizer provides several integration points for developers:

1. **Audio Processing Utilities**: Functions like `convert_audio()` for standardizing audio inputs
2. **Tokenization Interface**: Methods for converting between audio, features, and discrete codes
3. **Model Configuration**: YAML-based configuration for customizing model behavior
4. **Training Interface**: PyTorch Lightning integration for model training

These integration points facilitate usage in both standalone applications and as part of larger audio processing pipelines.

Sources: [README.md:38-147]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [decoder/__pycache__/experiment.cpython-310.pyc](decoder/__pycache__/experiment.cpython-310.pyc)
- [decoder/__pycache__/feature_extractors.cpython-310.pyc](decoder/__pycache__/feature_extractors.cpython-310.pyc)

</details>



This page details the main structural components that make up the WavTokenizer system. These components work together to enable WavTokenizer's ability to tokenize audio into discrete codes at a low token rate (40-75 tokens per second) while maintaining high reconstruction quality. For information about model variants, see [Model Variants](#2.2).

## Overview of Core Components

WavTokenizer follows a modular architecture with three primary components:

1. **Feature Extractor**: Extracts features from raw audio, including the discrete codec tokenization
2. **Backbone**: Processes the extracted features to improve reconstruction quality
3. **Head**: Transforms the processed features back into audio waveforms

```mermaid
flowchart TB
    subgraph "WavTokenizer Core Components"
        A["Raw Audio Input"] --> B["Feature Extractor"]
        B --> |"Features"| C["Backbone"]
        B --> |"Discrete Codes"| D["codes_to_features"]
        C --> E["Head"]
        D --> C
        E --> F["Reconstructed Audio"]
    end
```

Sources: [README.md:47-76]()

## Component Hierarchy and Interfaces

The WavTokenizer system uses interface-based design with specific implementations for each component:

```mermaid
classDiagram
    class WavTokenizer {
        +from_pretrained0802(config_path, model_path)
        +encode_infer(wav, bandwidth_id)
        +decode(features, bandwidth_id)
        +codes_to_features(audio_tokens)
    }
    
    class FeatureExtractor {
        <<interface>>
        +forward(audio)
    }
    
    class EncodecFeatures {
        -encodec_model
        -bandwidths
        -vq_bins
        +forward(audio, bandwidth_id)
        +infer(audio, bandwidth_id)
    }
    
    class Backbone {
        <<interface>>
        +forward(features)
    }
    
    class VocosBackbone {
        -input_channels
        -dim
        -intermediate_dim
        -num_layers
        +forward(features)
    }
    
    class Head {
        <<interface>>
        +forward(processed_features)
    }
    
    class ISTFTHead {
        -n_fft
        -hop_length
        +forward(processed_features)
    }
    
    WavTokenizer --> FeatureExtractor
    WavTokenizer --> Backbone
    WavTokenizer --> Head
    FeatureExtractor <|-- EncodecFeatures
    Backbone <|-- VocosBackbone
    Head <|-- ISTFTHead
```

Sources: [decoder/feature_extractors.cpython-310.pyc:1-171]()

## Feature Extractor

The Feature Extractor is responsible for converting raw audio waveforms into feature representations and discrete codes.

### FeatureExtractor Interface

The base `FeatureExtractor` class defines the interface for all feature extractors in the system:

```mermaid
classDiagram
    class FeatureExtractor {
        <<interface>>
        +forward(audio) Tensor
    }
    
    class MelSpectrogramFeatures {
        -mel_spec
        -padding
        +__init__(sample_rate, n_fft, hop_length, n_mels, padding)
        +forward(audio)
    }
    
    class EncodecFeatures {
        -encodec
        -bandwidths
        -frame_rate
        +__init__(encodec_model, bandwidths, train_codebooks, ...)
        +forward(audio, bandwidth_id)
        +infer(audio, bandwidth_id)
    }
    
    FeatureExtractor <|-- MelSpectrogramFeatures
    FeatureExtractor <|-- EncodecFeatures
```

The `forward()` method in this interface takes audio input and returns feature representations.

Sources: [decoder/feature_extractors.cpython-310.pyc:8-20]()

### EncodecFeatures Implementation

The primary feature extractor used in WavTokenizer is `EncodecFeatures`, which leverages the Encodec model to transform audio into features and discrete codes:

```mermaid
flowchart TB
    subgraph "EncodecFeatures Component"
        A["Audio Input"] --> B["Encodec Encoder"]
        B --> C["Vector Quantizer"]
        C --> D1["Quantized Features"]
        C --> D2["Discrete Codes"]
        C --> D3["Commitment Loss"]
        D1 --> E["Output Features"]
        D2 --> F["Output Codes"]
    end
```

Key parameters for `EncodecFeatures`:
- `encodec_model`: Specifies the Encodec model to use (default: "encodec_24khz")
- `bandwidths`: List of bandwidth values for different quality levels
- `vq_bins`: Number of codebook entries (default: 4096)
- `vq_kmeans`: Whether to use k-means clustering for codebook initialization

The `forward()` method takes audio and a bandwidth ID and returns:
1. Quantized features
2. Discrete codes
3. Commitment loss (for training)

The `infer()` method provides similar functionality but is optimized for inference.

Sources: [decoder/feature_extractors.cpython-310.pyc:70-117]()

## Backbone

The Backbone component processes the features extracted by the Feature Extractor to enhance their quality for audio reconstruction.

### Backbone Interface

The `Backbone` interface defines the contract for processing extracted features:

```mermaid
classDiagram
    class Backbone {
        <<interface>>
        +forward(features) Tensor
    }
    
    class VocosBackbone {
        -input_channels
        -dim
        -intermediate_dim
        -num_layers
        -residual_layers
        +__init__(input_channels, dim, intermediate_dim, num_layers)
        +forward(features)
    }
    
    Backbone <|-- VocosBackbone
```

The backbone receives feature representations and transforms them into processed features that are better suited for audio reconstruction.

### VocosBackbone Implementation

The `VocosBackbone` is the main implementation used in WavTokenizer:

```mermaid
flowchart LR
    subgraph "VocosBackbone Structure"
        A["Feature Input"] --> B["Initial Projection"]
        B --> C["Residual Layers (12 layers)"]
        C --> D["Final Projection"]
        D --> E["Processed Features"]
    end
```

Key parameters for `VocosBackbone`:
- `input_channels`: Number of input channels from the feature extractor
- `dim`: Hidden dimension size (768 for large models)
- `intermediate_dim`: Size of intermediate representations
- `num_layers`: Number of residual layers (typically 12)

The backbone applies a series of transformations to the input features, including residual connections, to improve their representational quality for audio reconstruction.

## Head

The Head component is responsible for transforming the processed features from the Backbone into audio waveforms.

### Head Interface

The `Head` interface defines the contract for generating audio from processed features:

```mermaid
classDiagram
    class Head {
        <<interface>>
        +forward(processed_features) Tensor
    }
    
    class ISTFTHead {
        -n_fft
        -hop_length
        +__init__(input_channels, n_fft, hop_length)
        +forward(processed_features)
    }
    
    Head <|-- ISTFTHead
```

### ISTFTHead Implementation

The `ISTFTHead` (Inverse Short-Time Fourier Transform Head) is the main implementation used in WavTokenizer. It converts processed features into the time domain using an ISTFT operation:

```mermaid
flowchart LR
    subgraph "ISTFTHead Processing"
        A["Processed Features"] --> B["Feature Reshaping"]
        B --> C["ISTFT Operation"]
        C --> D["Audio Waveform"]
    end
```

Key parameters for `ISTFTHead`:
- `input_channels`: Number of input channels from the backbone
- `n_fft`: FFT size for the transform
- `hop_length`: Hop length between frames

The head converts the frequency-domain representation back into a time-domain audio signal that can be played back.

## WavTokenizer Integration

The `WavTokenizer` class integrates all these components into a cohesive system. Its key methods are:

```mermaid
flowchart TD
    A["WavTokenizer"] --> B["from_pretrained0802(config_path, model_path)"]
    A --> C["encode_infer(wav, bandwidth_id)"]
    A --> D["decode(features, bandwidth_id)"]
    A --> E["codes_to_features(audio_tokens)"]
    
    subgraph "encode_infer method"
        C --> C1["Feature Extractor (infer)"]
        C1 --> C2["Return features, discrete_code"]
    end
    
    subgraph "decode method"
        D --> D1["Backbone Processing"]
        D1 --> D2["Head Processing"]
        D2 --> D3["Return Audio"]
    end
    
    subgraph "codes_to_features method"
        E --> E1["Convert Codes to Features"]
        E1 --> E2["Return Features"]
    end
```

Sources: [README.md:52-112]()

### API Functions

The main functionality exposed by the WavTokenizer class includes:

1. **Initialization**: 
   ```python
   wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
   ```

2. **Encoding**:
   ```python
   features, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id)
   ```

3. **Decoding from Features**:
   ```python
   audio_out = wavtokenizer.decode(features, bandwidth_id)
   ```

4. **Decoding from Codes**:
   ```python
   features = wavtokenizer.codes_to_features(audio_tokens)
   audio_out = wavtokenizer.decode(features, bandwidth_id)
   ```

Sources: [README.md:52-112]()

## Data Flow Through Components

The complete flow of data through the WavTokenizer system during the encoding and decoding process:

```mermaid
flowchart TB
    subgraph "Encoding Process"
        A1["Raw Audio"] --> B1["EncodecFeatures.infer()"]
        B1 --> C1["Features"]
        B1 --> D1["Discrete Codes"]
    end
    
    subgraph "Decoding from Features"
        C1 --> E1["VocosBackbone"]
        E1 --> F1["ISTFTHead"]
        F1 --> G1["Reconstructed Audio"]
    end
    
    subgraph "Decoding from Codes"
        D1 --> H1["codes_to_features()"]
        H1 --> E1
    end
```

Sources: [README.md:52-112]()

## Component Communication

The interaction between components follows a well-defined pattern:

1. The `WavTokenizer` class coordinates all operations and maintains references to the various components.
2. During encoding, audio is passed to the `EncodecFeatures` component, which returns features and discrete codes.
3. During decoding from features, the features are processed by the `VocosBackbone` and then transformed into audio by the `ISTFTHead`.
4. During decoding from codes, the `codes_to_features` method converts codes back to features, which are then processed as in step 3.

This modular design allows for easy swapping of components and experimentation with different architectures while maintaining a consistent interface.

## Summary

The WavTokenizer system's core components form a cohesive pipeline for audio tokenization and reconstruction. The feature extractor converts audio into a compact representation, the backbone processes this representation to enhance its quality, and the head transforms it back into audio. The `WavTokenizer` class provides a unified interface for using these components together, enabling efficient audio tokenization at 40-75 tokens per second while maintaining high reconstruction quality.

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the different WavTokenizer model variants available within the repository. It covers the naming conventions, key specifications, architectural differences, and recommended use cases for each model size. For information about general system architecture and core components, see [Core Components](#2.1).

## Model Naming Convention

WavTokenizer models follow a consistent naming pattern that encodes key specifications:

```
WavTokenizer-[size]-[frames]-[samplerate]-[codebooksize]
```

Where:
- **size**: Model capacity (small, medium, large)
- **frames**: Frame rate (320 or 600), determining tokens per second (75 or 40)
- **samplerate**: Audio sample rate in Hz (24k)
- **codebooksize**: Size of the codebook (4096)

For example, `WavTokenizer-medium-320-24k-4096` indicates a medium-sized model operating at 320 frames (75 tokens/second), 24kHz sample rate, with a 4096-sized codebook.

Sources: [README.md:116-124]()

## Available Model Variants

WavTokenizer offers three main model sizes, each with different capabilities and resource requirements:

```mermaid
graph TD
    subgraph "WavTokenizer Model Variants"
        A["Small Models"] --> A1["WavTokenizer-small-600-24k-4096<br>(40 tokens/s, Speech)"]
        A --> A2["WavTokenizer-small-320-24k-4096<br>(75 tokens/s, Speech)"]
        
        B["Medium Models"] --> B1["WavTokenizer-medium-320-24k-4096<br>(75 tokens/s, Speech+Audio+Music)"]
        
        C["Large Models"] --> C1["WavTokenizer-large-600-24k-4096<br>(40 tokens/s, Speech+Audio+Music)"]
        C --> C2["WavTokenizer-large-320-24k-4096<br>(75 tokens/s, Speech+Audio+Music)"]
    end
```

Sources: [README.md:116-124]()

### Model Specifications Comparison

The following table provides a detailed comparison of the model variants:

| Model Name | Token Rate | Training Corpus | Domain Coverage | Hugging Face | 
|------------|------------|-----------------|-----------------|--------------|
| WavTokenizer-small-600-24k-4096 | 40 tokens/s | LibriTTS | Speech | Available |
| WavTokenizer-small-320-24k-4096 | 75 tokens/s | LibriTTS | Speech | Available |
| WavTokenizer-medium-320-24k-4096 | 75 tokens/s | 10,000 Hours | Speech, Audio, Music | Available |
| WavTokenizer-large-600-24k-4096 | 40 tokens/s | 80,000 Hours | Speech, Audio, Music | Available |
| WavTokenizer-large-320-24k-4096 | 75 tokens/s | 80,000 Hours | Speech, Audio, Music | Available |

Sources: [README.md:116-124]()

## Architectural Characteristics

Each model size category has distinct architectural characteristics that impact its capabilities and performance:

```mermaid
classDiagram
    class BaseWavTokenizer {
        +encode_infer()
        +decode()
        +codes_to_features()
    }
    
    class SmallModel {
        -BackboneSize: 600 or 320
        -TrainingCorpus: LibriTTS
        -Domain: Speech only
        -ParameterCount: ~15-25M
    }
    
    class MediumModel {
        -BackboneSize: 320
        -TrainingCorpus: 10k hours
        -Domain: Speech, Audio, Music
        -ParameterCount: ~40-60M
    }
    
    class LargeModel {
        -BackboneSize: 600 or 320
        -TrainingCorpus: 80k hours
        -Domain: Speech, Audio, Music
        -ParameterCount: ~100-150M
    }
    
    BaseWavTokenizer <|-- SmallModel
    BaseWavTokenizer <|-- MediumModel
    BaseWavTokenizer <|-- LargeModel
```

Sources: [README.md:116-124]()

### Token Rate Significance

The model variants operate at two primary token rates:

1. **40 tokens per second** (600 frames):
   - Lower token rate, suitable for applications requiring more compression
   - Used in `-600-` models
   - Provides efficient representation for speech and audio

2. **75 tokens per second** (320 frames):
   - Higher token rate, offering better audio quality reconstruction
   - Used in `-320-` models
   - Suitable for applications requiring higher fidelity

The frame rate (600 or 320) in the model name directly controls the token rate, with 600 frames corresponding to 40 tokens/second and 320 frames corresponding to 75 tokens/second.

Sources: [README.md:12-14](), [README.md:116-124]()

## Domain Coverage

Model variants differ in their domain coverage based on their training corpus:

```mermaid
flowchart TD
    subgraph "Domain Coverage by Model Size"
        A["Small Models<br>LibriTTS trained"] --> A1["Speech Domain"]
        
        B["Medium Models<br>10k hours trained"] --> B1["Speech Domain"]
        B --> B2["Audio Domain"]
        B --> B3["Music Domain"]
        
        C["Large Models<br>80k hours trained"] --> C1["Speech Domain"]
        C --> C2["Audio Domain"]
        C --> C3["Music Domain"]
    end
```

- **Small models**: Focused on speech applications, trained on LibriTTS dataset
- **Medium models**: Cover speech, audio, and music domains with improved quality, trained on 10,000 hours of data
- **Large models**: Cover all domains with the highest quality, trained on 80,000 hours of data

Sources: [README.md:116-124]()

## Usage Recommendations

The choice of model variant depends on your specific use case:

### Small Models

- **Ideal for**: Speech-only applications with limited computational resources
- **Advantages**: Faster inference, smaller memory footprint
- **Limitations**: Limited to speech domain, lower reconstruction quality compared to larger models

### Medium Models

- **Ideal for**: General-purpose audio applications spanning speech, music, and audio
- **Advantages**: Good balance between quality and computational requirements
- **Limitations**: Lower quality than large models for complex audio scenes

### Large Models

- **Ideal for**: High-quality audio applications requiring optimal reconstruction
- **Advantages**: Best audio quality, coverage of multiple domains
- **Limitations**: Higher computational requirements, slower inference

## Token Rate Selection Guide

The token rate (40 vs 75 tokens/second) affects the compression-quality tradeoff:

| Token Rate | Recommended For | Quality vs. Compression |
|------------|-----------------|-------------------------|
| 40 tokens/s | Audio language modeling, efficient storage | Higher compression, adequate quality |
| 75 tokens/s | High-fidelity applications, music generation | Better quality, less compression |

Sources: [README.md:12-14](), [README.md:116-124]()

## Model Loading in Code

To load a specific model variant, use the following code pattern:

```python
from decoder.pretrained import WavTokenizer

# Configuration and model paths vary by variant
config_path = "./configs/xxx.yaml"  # Path to model-specific config
model_path = "./xxx.ckpt"           # Path to model-specific checkpoint

# Load the model
wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
```

The configurations for different model variants are available on the Hugging Face model hub linked in the project README.

Sources: [README.md:60-76]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive instructions for using WavTokenizer, an efficient acoustic discrete codec tokenizer designed for audio language modeling. It covers installation, inference with pre-trained models, and how to train your own models. For an overview of the system architecture, see [System Architecture](#2).

## Table of Contents
- [Installation](#installation)
- [Using Pre-trained Models for Inference](#using-pre-trained-models-for-inference)
- [Training New Models](#training-new-models)
- [Available Model Variants](#available-model-variants)

## Installation

Setting up WavTokenizer requires Python 3.9 and several dependencies. Follow these steps to get started:

1. Create a new Conda environment:
   ```bash
   conda create -n wavtokenizer python=3.9
   conda activate wavtokenizer
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

The requirements include PyTorch 2.0.0, torchaudio 2.0.1, and several other libraries for audio processing and machine learning.

Sources: [README.md:38-46](), [requirements.txt:1-18]()

## Using Pre-trained Models for Inference

WavTokenizer supports three main inference workflows: audio reconstruction, discrete code generation, and code-to-audio reconstruction.

### Workflow Diagram

```mermaid
flowchart LR
    Audio["Raw Audio\n(.wav file)"] --> |"convert_audio()"| ProcessedAudio["Processed Audio\n(24kHz, mono)"]
    ProcessedAudio --> |"wavtokenizer.encode_infer()"| Node["Features & Discrete Codes"]
    Node --> |"wavtokenizer.decode()"| ReconstructedAudio["Reconstructed Audio"]
    Node --> DiscreteCodes["Discrete Codes\n(for LLMs)"]
    DiscreteCodes --> |"wavtokenizer.codes_to_features()"| Features["Feature Representations"]
    Features --> |"wavtokenizer.decode()"| ReconstructedAudio2["Reconstructed Audio\nfrom Codes"]
```

Sources: [README.md:48-112]()

### Model Loading

First, initialize the WavTokenizer model from a config file and checkpoint:

```python
from decoder.pretrained import WavTokenizer
import torch

# Choose device (CPU or GPU)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Load model from checkpoint
config_path = "./configs/your_config.yaml"
model_path = "./your_model.ckpt"
wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
wavtokenizer = wavtokenizer.to(device)
```

### Workflow 1: Audio Reconstruction

To encode audio and then decode it back:

```python
from encoder.utils import convert_audio
import torchaudio

# Load and process audio
wav, sr = torchaudio.load("your_audio.wav")
wav = convert_audio(wav, sr, 24000, 1)  # Convert to 24kHz mono
bandwidth_id = torch.tensor([0])
wav = wav.to(device)

# Encode and decode
features, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=bandwidth_id)
audio_out = wavtokenizer.decode(features, bandwidth_id=bandwidth_id)

# Save reconstructed audio
torchaudio.save("reconstructed_audio.wav", audio_out, sample_rate=24000, 
                encoding='PCM_S', bits_per_sample=16)
```

### Workflow 2: Generating Discrete Codes

To extract just the discrete codes from audio (e.g., for use with language models):

```python
from encoder.utils import convert_audio
import torchaudio

# Load and process audio
wav, sr = torchaudio.load("your_audio.wav")
wav = convert_audio(wav, sr, 24000, 1)
bandwidth_id = torch.tensor([0])
wav = wav.to(device)

# Extract discrete codes
_, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=bandwidth_id)
print(discrete_code)  # These tokens can be used for language modeling
```

### Workflow 3: Audio Reconstruction from Codes

To reconstruct audio directly from discrete codes:

```python
# Assuming you have audio_tokens from a language model or stored from previous extraction
# audio_tokens should have shape [n_q, 1, t] or [n_q, t] where:
# - n_q: number of quantizers
# - t: sequence length

# Convert codes to features
features = wavtokenizer.codes_to_features(audio_tokens)
bandwidth_id = torch.tensor([0])

# Decode features to audio
audio_out = wavtokenizer.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:48-112]()

## Training New Models

Training your own WavTokenizer model involves three main steps: preparing the dataset, configuring the training parameters, and running the training process.

### Training Workflow

```mermaid
flowchart TD
    A["Audio Dataset"] --> B["Data Preparation\n(demo.txt format)"]
    B --> C["Configuration\n(YAML file)"]
    C --> D["Training Script\n(train.py)"]
    D --> E["Trained Model"]
    
    subgraph "Configuration Parameters"
        F["batch_size"]
        G["filelist_path"]
        H["save_dir"]
        I["device"]
    end
    
    C --- F & G & H & I
```

Sources: [README.md:127-147]()

### Step 1: Prepare Training Dataset

Prepare your audio dataset in a format similar to the demo file:

```
# Format your data list in a text file like ./data/demo.txt
# Each line typically contains a path to an audio file and possibly metadata
```

### Step 2: Configure Training Parameters

Create or modify a YAML configuration file (e.g., `./configs/your_config.yaml`) with the following parameters:

```yaml
# Essential parameters to set in your config file
data:
  batch_size: 16  # Adjust based on your GPU memory
  filelist_path: "./data/your_dataset.txt"  # Path to your prepared dataset file

trainer:
  save_dir: "./checkpoints"  # Directory to save model checkpoints
  device: "cuda:0"  # GPU device to use
```

Other parameters in the configuration file control model architecture, learning rates, loss functions, etc.

### Step 3: Start Training

Run the training script with your configuration:

```bash
cd ./WavTokenizer
python train.py fit --config ./configs/your_config.yaml
```

The training uses PyTorch Lightning, which provides features like automatic checkpointing, logging, and distributed training. For more detailed customization of the training pipeline, refer to the [PyTorch Lightning documentation](https://lightning.ai/docs/pytorch/stable/).

Sources: [README.md:127-147]()

## Available Model Variants

WavTokenizer offers several pre-trained models with different capabilities and token rates. The model naming convention follows: `WavTokenizer-{size}-{frame_length}-{sample_rate}-{codebook_size}`.

### Model Comparison

| Model | HuggingFace Link | Token Rate | Domain | Training Data |
|-------|-----------------|------------|--------|--------------|
| WavTokenizer-small-600-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer/blob/main/WavTokenizer_small_600_24k_4096.ckpt) | 40 tokens/s | Speech | LibriTTS |
| WavTokenizer-small-320-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer/blob/main/WavTokenizer_small_320_24k_4096.ckpt) | 75 tokens/s | Speech | LibriTTS |
| WavTokenizer-medium-320-24k-4096 | [🤗 Link](https://huggingface.co/collections/novateur/wavtokenizer-medium-large-66de94b6fd7d68a2933e4fc0) | 75 tokens/s | Speech, Audio, Music | 10,000 hours |
| WavTokenizer-large-600-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer-large-unify-40token) | 40 tokens/s | Speech, Audio, Music | 80,000 hours |
| WavTokenizer-large-320-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer-large-speech-75token) | 75 tokens/s | Speech, Audio, Music | 80,000 hours |

### Model Selection Guide

```mermaid
flowchart TD
    Start["Choose a Model"] --> Q1{"What's your priority?"}
    Q1 -->|"Token Efficiency"| Q2{"40 tokens/s"}
    Q1 -->|"Temporal Resolution"| Q3{"75 tokens/s"}
    
    Q2 --> Q4{"Domain?"}
    Q3 --> Q5{"Domain?"}
    
    Q4 -->|"Speech only"| M1["WavTokenizer-small-600-24k-4096"]
    Q4 -->|"Multi-domain"| M2["WavTokenizer-large-600-24k-4096"]
    
    Q5 -->|"Speech only"| M3["WavTokenizer-small-320-24k-4096"]
    Q5 -->|"Multi-domain (smaller)"| M4["WavTokenizer-medium-320-24k-4096"]
    Q5 -->|"Multi-domain (larger)"| M5["WavTokenizer-large-320-24k-4096"]
```

### Model Selection Considerations:

1. **Token Rate**:
   - 40 tokens/s models (frame length 600) offer more efficient representation
   - 75 tokens/s models (frame length 320) provide higher temporal resolution

2. **Model Size**:
   - Small models work well for speech but have limited cross-domain capabilities
   - Medium models offer a good balance between quality and computational requirements
   - Large models provide the best quality across all domains but require more computational resources

3. **Domain Coverage**:
   - Speech-only models are optimized for human speech
   - Multi-domain models can handle speech, music, and general audio

Sources: [README.md:114-124]()

## Conclusion

This guide covered the basic usage of WavTokenizer, including installation, inference with pre-trained models, and training new models. The system provides a flexible framework for representing audio with discrete tokens at low token rates while maintaining good reconstruction quality.

For more detailed information on the system architecture and technical implementation, refer to [System Architecture](#2) and [Technical Details](#4).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides step-by-step instructions for installing WavTokenizer, an efficient acoustic discrete codec tokenizer designed for audio language modeling. For information about using WavTokenizer after installation, see [Inference](#3.2).

## Prerequisites

Before installing WavTokenizer, ensure your system meets the following requirements:

- Python 3.9
- CUDA-compatible GPU (recommended for training and faster inference)
- At least 4GB of available disk space
- Internet connection to download dependencies and models

## Installation Process

```mermaid
flowchart LR
    A["Prerequisites Check"] --> B["Create Conda Environment"]
    B --> C["Install Dependencies"]
    C --> D["Verify Installation"]
    D --> E["Download Pre-trained Models"]
    
    subgraph "Optional Steps"
        F["Clone Repository"]
        G["Set up for Development"]
    end
    
    E -.-> F
    F -.-> G
```

Sources: [README.md:38-46]()

### Environment Setup

WavTokenizer is recommended to be installed in a dedicated Python environment using Conda:

1. If you don't have Conda installed, download and install [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or [Anaconda](https://www.anaconda.com/download).

2. Create a new Conda environment:
   ```bash
   conda create -n wavtokenizer python=3.9
   conda activate wavtokenizer
   ```

Sources: [README.md:43-44]()

### Installing Dependencies

Install the required dependencies using pip:

```bash
pip install -r requirements.txt
```

The requirements file includes the following key dependencies:

| Category | Dependencies |
|----------|-------------|
| Core ML Framework | torch==2.0.0, torchaudio==2.0.1 |
| Audio Processing | encodec==0.1.1, soundfile==0.12.1, librosa, pesq, torchcrepe |
| ML Components | einops==0.6.1, transformers==4.28.1, pytorch-lightning==1.8.6 |
| Data Management | scipy==1.10.1, numpy==1.23.5 |
| Utilities | pyyaml==6.0, huggingface_hub==0.23.0, tensorboardX==2.6, matplotlib==3.7.1, jsonargparse[signatures]>=4.15.2 |
| Additional Tools | fairseq |

Sources: [requirements.txt:1-18](), [README.md:45]()

## Dependency Relationships

```mermaid
graph TD
    subgraph "WavTokenizer System"
        WT["WavTokenizer"]
    end
    
    subgraph "Core Dependencies"
        PT["PyTorch (torch)"]
        PTA["TorchAudio"]
        PL["PyTorch Lightning"]
        EC["EnCodec"]
        HF["Hugging Face Hub"]
    end
    
    subgraph "Audio Processing"
        SF["SoundFile"]
        LR["Librosa"]
        PESQ["PESQ"]
        TC["TorchCrepe"]
    end
    
    subgraph "Utilities"
        EI["Einops"]
        SC["SciPy"]
        NP["NumPy"]
        YM["PyYAML"]
        TR["Transformers"]
        TX["TensorboardX"]
        MT["Matplotlib"]
        JA["JSONArgparse"]
        FS["Fairseq"]
    end
    
    WT --> PT & PTA & PL & EC & HF
    PT --> EI & SC & NP
    PTA --> SF & LR & PESQ & TC
    PL --> TX
    HF --> TR
    WT --> YM & MT & JA & FS
```

Sources: [requirements.txt:1-18]()

## Installation Methods

### Method 1: Using Pre-built Packages

This is the recommended method for most users:

1. Create and activate the Conda environment as shown above
2. Install dependencies using the requirements file
3. Download pre-trained models as needed (see [Inference](#3.2))

### Method 2: From Source (For Developers)

If you want to modify the code or contribute to development:

1. Clone the repository:
   ```bash
   git clone https://github.com/jishengpeng/WavTokenizer.git
   cd WavTokenizer
   ```

2. Create the Conda environment and install dependencies:
   ```bash
   conda create -n wavtokenizer python=3.9
   conda activate wavtokenizer
   pip install -r requirements.txt
   ```

## Verifying Installation

To verify your installation, you can run a simple test to check if the core components work:

```python
import torch
from decoder.pretrained import WavTokenizer

# Check if required packages are available
print(f"PyTorch version: {torch.__version__}")
try:
    import torchaudio
    print(f"TorchAudio version: {torchaudio.__version__}")
except ImportError:
    print("TorchAudio not installed")

# Try to import WavTokenizer
try:
    print("WavTokenizer module imported successfully")
except ImportError:
    print("WavTokenizer import failed")
```

## Downloading Pre-trained Models

WavTokenizer provides several pre-trained models with different capabilities:

| Model | HuggingFace Link | Token Rate | Domain |
|-------|-----------------|------------|--------|
| WavTokenizer-small-600-24k-4096 | [Link](https://huggingface.co/novateur/WavTokenizer/blob/main/WavTokenizer_small_600_24k_4096.ckpt) | 40 tokens/s | Speech |
| WavTokenizer-small-320-24k-4096 | [Link](https://huggingface.co/novateur/WavTokenizer/blob/main/WavTokenizer_small_320_24k_4096.ckpt) | 75 tokens/s | Speech |
| WavTokenizer-medium-320-24k-4096 | [Link](https://huggingface.co/collections/novateur/wavtokenizer-medium-large-66de94b6fd7d68a2933e4fc0) | 75 tokens/s | Speech, Audio, Music |
| WavTokenizer-large-600-24k-4096 | [Link](https://huggingface.co/novateur/WavTokenizer-large-unify-40token) | 40 tokens/s | Speech, Audio, Music |
| WavTokenizer-large-320-24k-4096 | [Link](https://huggingface.co/novateur/WavTokenizer-large-speech-75token) | 75 tokens/s | Speech, Audio, Music |

To download these models, you can use the Hugging Face Hub interface:

```python
from huggingface_hub import hf_hub_download

# Example: Download WavTokenizer-small model
model_path = hf_hub_download(repo_id="novateur/WavTokenizer", 
                            filename="WavTokenizer_small_600_24k_4096.ckpt")
print(f"Model downloaded to: {model_path}")
```

Sources: [README.md:114-124]()

## System Integration

```mermaid
flowchart TD
    subgraph "WavTokenizer Installation"
        ID["Installation Dependencies"]
        IC["Installation Configuration"]
        IM["Installation Models"]
    end
    
    subgraph "WavTokenizer Core Components"
        WT["WavTokenizer Class"]
        FE["Feature Extractor"]
        BB["Backbone"]
        HD["Head"]
    end
    
    subgraph "Feature Components"
        EF["EncodecFeatures"]
        VB["VocosBackbone"]
        IH["ISTFTHead"]
    end
    
    ID --> WT
    IC --> WT
    IM --> WT
    
    WT --> FE & BB & HD
    FE --> EF
    BB --> VB
    HD --> IH
```

Sources: [README.md:38-46](), [README.md:114-124]()

## Troubleshooting

Here are solutions to common installation issues:

1. **CUDA compatibility issues**:
   - Ensure your CUDA version is compatible with the installed PyTorch version
   - Try installing PyTorch with the specific CUDA version your system has

2. **Dependencies conflicts**:
   - Use a fresh conda environment to avoid conflicts
   - If conflicts occur, try installing dependencies one by one to identify problematic packages

3. **Model download failures**:
   - Check your internet connection
   - Verify you have sufficient disk space
   - Ensure you have the latest version of huggingface_hub

## Licensing Information

WavTokenizer is released under the MIT License, which allows for both personal and commercial use with proper attribution.

Sources: [LICENSE:1-22]()

## Next Steps

After completing the installation, refer to the [Inference](#3.2) guide to learn how to use WavTokenizer for audio processing and tokenization tasks.

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [decoder/__pycache__/__init__.cpython-310.pyc](decoder/__pycache__/__init__.cpython-310.pyc)
- [decoder/__pycache__/__init__.cpython-38.pyc](decoder/__pycache__/__init__.cpython-38.pyc)

</details>



This page provides a comprehensive guide on using WavTokenizer for audio inference. It covers the process of encoding audio into discrete tokens, reconstructing audio from these tokens, and the complete inference workflow. For information about training new models, see [Training New Models](#3.3).

## 1. Inference Overview

WavTokenizer supports three main inference operations:
- Converting raw audio to discrete codes (encoding)
- Converting discrete codes back to audio features
- Reconstructing audio from features (decoding)

```mermaid
flowchart LR
    subgraph "WavTokenizer Inference Pipeline"
        A["Raw Audio<br>(24kHz, mono)"] --> B["encode_infer()"]
        B --> C["Features"] & D["Discrete Codes"]
        D --> E["codes_to_features()"] --> F["Features"]
        C & F --> G["decode()"] --> H["Reconstructed Audio"]
    end
```

Sources: [README.md:47-112]()

## 2. Loading Pre-trained Models

Before running inference, you must load a pre-trained WavTokenizer model.

```python
from decoder.pretrained import WavTokenizer
import torch

device = torch.device('cpu')  # or 'cuda' for GPU

config_path = "./configs/your_config.yaml"
model_path = "./your_model.ckpt"

# Initialize WavTokenizer
wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
wavtokenizer = wavtokenizer.to(device)
```

WavTokenizer provides several pre-trained models with different characteristics:

| Model Type | Token Rate | Domain |
|------------|------------|--------|
| Small      | 40 or 75 tokens/s | Speech |
| Medium     | 75 tokens/s | Speech, Audio, Music |
| Large      | 40 or 75 tokens/s | Speech, Audio, Music |

Sources: [README.md:66-66](), [README.md:92-94](), [README.md:114-123]()

## 3. Audio Encoding

The encoding process converts raw audio into both internal features and discrete code tokens.

```mermaid
flowchart TD
    A["Raw Audio"] --> B["convert_audio()"]
    B["convert_audio()"] --> C["Normalized Audio<br>(24kHz, mono)"]
    C --> D["encode_infer()"]
    D --> E["Features<br>(Continuous representation)"]
    D --> F["Discrete Codes<br>(40-75 tokens/second)"]
```

### 3.1 Audio Preparation

Before encoding, audio must be properly formatted:

```python
from encoder.utils import convert_audio
import torchaudio
import torch

# Load audio
wav, sr = torchaudio.load(audio_path)

# Convert to mono 24kHz (required for WavTokenizer)
wav = convert_audio(wav, sr, 24000, 1)
wav = wav.to(device)
```

### 3.2 Audio Encoding

Once the audio is prepared, encode it to obtain features and discrete codes:

```python
# Specify bandwidth ID (usually 0)
bandwidth_id = torch.tensor([0])

# Encode audio to get both features and discrete codes
features, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=bandwidth_id)
```

Sources: [README.md:70-74](), [README.md:96-100]()

## 4. Working with Discrete Codes

The discrete codes are the tokenized representation of audio which can be used as input to language models or stored efficiently.

### 4.1 Discrete Code Format

Discrete codes are returned as a tensor with shape `[n_q, 1, t]` or `[n_q, t]` where:
- `n_q`: Number of quantizers
- `t`: Number of time steps (depends on audio length and token rate)

### 4.2 Converting Codes to Features

To convert discrete codes back to features for audio reconstruction:

```python
# Assuming audio_tokens has shape [n_q, 1, t] or [n_q, t]
features = wavtokenizer.codes_to_features(audio_tokens)
```

Sources: [README.md:108-109]()

## 5. Audio Decoding

The decoding process reconstructs audio from features:

```mermaid
flowchart LR
    A["Features"] --> B["decode()"]
    B --> C["Reconstructed Audio"]
    D["bandwidth_id"] --> B
```

```python
# Reconstruct audio from features
bandwidth_id = torch.tensor([0])
audio_out = wavtokenizer.decode(features, bandwidth_id=bandwidth_id)

# Save the reconstructed audio
torchaudio.save(
    output_path, 
    audio_out, 
    sample_rate=24000, 
    encoding='PCM_S', 
    bits_per_sample=16
)
```

Sources: [README.md:75-76](), [README.md:110-111]()

## 6. End-to-End Inference Examples

### 6.1 Complete Audio Reconstruction Workflow

```python
from encoder.utils import convert_audio
import torchaudio
import torch
from decoder.pretrained import WavTokenizer

device = torch.device('cpu')  # or 'cuda' for GPU

# 1. Load model
config_path = "./configs/your_config.yaml"
model_path = "./your_model.ckpt"
audio_outpath = "reconstructed_audio.wav"

wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
wavtokenizer = wavtokenizer.to(device)

# 2. Load and prepare audio
wav, sr = torchaudio.load(audio_path)
wav = convert_audio(wav, sr, 24000, 1)
wav = wav.to(device)

# 3. Encode audio
bandwidth_id = torch.tensor([0])
features, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=bandwidth_id)

# 4. Decode to reconstruct audio
audio_out = wavtokenizer.decode(features, bandwidth_id=bandwidth_id)

# 5. Save reconstructed audio
torchaudio.save(
    audio_outpath, 
    audio_out, 
    sample_rate=24000, 
    encoding='PCM_S', 
    bits_per_sample=16
)
```

### 6.2 Discrete Code Generation

```python
# Steps 1-3 same as above for loading model and preparing audio
# Then:
_, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=bandwidth_id)
# discrete_code can now be used for storage or as input to language models
```

### 6.3 Audio Reconstruction from Codes

```python
# Assuming you have discrete codes (audio_tokens)
features = wavtokenizer.codes_to_features(audio_tokens)
bandwidth_id = torch.tensor([0])
audio_out = wavtokenizer.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:52-112]()

## 7. Inference System Architecture

The following diagram shows how the inference components interact with the core WavTokenizer architecture:

```mermaid
classDiagram
    class "WavTokenizer" {
        +from_pretrained0802(config_path, model_path)
        +encode_infer(wav, bandwidth_id)
        +decode(features, bandwidth_id)
        +codes_to_features(audio_tokens)
    }

    class "EncodecFeatures" {
        -encodec_model
        -bandwidths
        -vq_bins
        +forward(audio, bandwidth_id)
    }

    class "VocosBackbone" {
        -input_channels
        -dim
        -intermediate_dim
        -num_layers
        +forward(features)
    }

    class "ISTFTHead" {
        -n_fft
        -hop_length
        +forward(processed_features)
    }

    "WavTokenizer" --> "EncodecFeatures" : uses
    "WavTokenizer" --> "VocosBackbone" : uses
    "WavTokenizer" --> "ISTFTHead" : uses
```

During inference:
1. `encode_infer()` uses EncodecFeatures to convert audio to features and discrete codes
2. `codes_to_features()` converts discrete codes back to features representation
3. `decode()` uses VocosBackbone and ISTFTHead to convert features to audio

Sources: [README.md:52-112]()

## 8. Bandwidth IDs and Model Selection

The `bandwidth_id` parameter controls the quality and bitrate of the encoding. It's typically set to 0 for most use cases.

Different WavTokenizer models operate at different token rates:
- 40 tokens/second models: Suitable for speech applications that need lower token rates
- 75 tokens/second models: Provide higher fidelity for speech, music, and general audio

For optimal results, choose the model appropriate for your domain:
- Speech-only applications: Small models may be sufficient
- General audio applications: Medium or Large models are recommended

Sources: [README.md:114-123]()

---

# Page: Training New Models

# Training New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml)
- [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml)

</details>



This page provides comprehensive instructions for training your own WavTokenizer models from scratch or fine-tuning existing ones. For information about using pre-trained models for inference, see [Inference](#3.2).

## Overview of Training Process

Training a WavTokenizer model involves three key steps:

1. Dataset preparation
2. Configuration setup
3. Training execution

```mermaid
flowchart TD
    A["Dataset Preparation"] --> B["Configuration Setup"]
    B --> C["Training Execution"]
    
    subgraph "Dataset Preparation"
        A1["Collect Audio Files"] --> A2["Create Dataset Manifest"]
        A2 --> A3["Verify Data Format"]
    end
    
    subgraph "Configuration Setup"
        B1["Select Base Config"] --> B2["Adjust Parameters"]
        B2 --> B3["Configure Training Environment"]
    end
    
    subgraph "Training Execution"
        C1["Launch Training"] --> C2["Monitor Progress"]
        C2 --> C3["Evaluate & Save Model"]
    end
```

Sources: [README.md:127-147]()</file>

## Dataset Preparation

Before training, you need to prepare a dataset manifest that points to your audio files. WavTokenizer uses a simple text file listing paths to audio files.

### Dataset Format

Create a text file similar to the demo file in the repository. Each line should contain the absolute path to a single audio file.

```
/path/to/audio1.wav
/path/to/audio2.wav
/path/to/audio3.wav
...
```

WavTokenizer expects audio files to be:
- Single-channel (mono)
- 24kHz sample rate (will be resampled by the dataloader if needed)
- Compatible with common audio formats (WAV, FLAC, etc.)

Sources: [README.md:128-132]()

## Configuration Setup

WavTokenizer uses YAML configuration files to control all aspects of model architecture and training. There are two primary configuration templates available:

1. 40 tokens per second model: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml]()
2. 75 tokens per second model: [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml]()

### Key Configuration Parameters

The configuration file is divided into several main sections:

```mermaid
flowchart TD
    A["Configuration File"] --> B["Data Module"]
    A --> C["Model Architecture"]
    A --> D["Training Settings"]
    
    subgraph "Data Module"
        B1["Training Data Path"]
        B2["Validation Data Path"]
        B3["Sample Rate (24kHz)"]
        B4["Segment Length (3s)"]
        B5["Batch Size"]
    end
    
    subgraph "Model Architecture"
        C1["Feature Extractor"]
        C2["Backbone Network"]
        C3["Output Head"]
        
        C1 --> C11["Encodec Model"]
        C1 --> C12["VQ Parameters"]
        C1 --> C13["Downsampling Factors"]
        
        C2 --> C21["Dimensions"]
        C2 --> C22["Layer Count"]
        
        C3 --> C31["ISTFT Parameters"]
    end
    
    subgraph "Training Settings"
        D1["Learning Rate"]
        D2["Loss Coefficients"]
        D3["Hardware Config"]
        D4["Evaluation Metrics"]
        D5["Checkpointing"]
    end
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:1-93](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:1-93]()

### Critical Parameters to Modify

At minimum, you should modify these parameters in the configuration file:

1. **Data Paths**:
   - `filelist_path` for both training and validation datasets
   
2. **Training Environment**:
   - `batch_size` (adjust according to your available GPU memory)
   - `devices` (specify which GPUs to use)
   - `strategy` (use 'ddp' for multi-GPU training)
   
3. **Model Output**:
   - `save_dir` for model checkpoints and logs

4. **Token Rate**:
   - For 40 tokens/second models, use the configuration with `hop_length: 600`
   - For 75 tokens/second models, use the configuration with `hop_length: 320`

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:7-11, 65, 71, 91-92](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:7-11, 64, 71, 91-92]()

### Model Architecture Configuration

WavTokenizer consists of three main components, all configurable in the YAML file:

1. **Feature Extractor**: Converts audio to feature representations
   - Controls the Vector Quantization parameters
   - Sets the number of codebooks and codebook sizes
   - Controls the downsampling factors that determine token rate

2. **Backbone**: Processes the extracted features
   - Sets model dimensions and depth
   - Controls the transformer-based architecture

3. **Head**: Converts processed features back to audio
   - Sets ISTFT parameters
   - Controls the audio reconstruction method

```mermaid
classDiagram
    class "WavTokenizer" {
        +Feature Extractor
        +Backbone
        +Head
        +Training parameters
    }
    
    class "Feature Extractor" {
        +EncodecFeatures
        -vq_bins: int
        -vq_kmeans: int
        -num_quantizers: int
        -dowmsamples: int[]
    }
    
    class "Backbone" {
        +VocosBackbone
        -input_channels: int
        -dim: int
        -intermediate_dim: int
        -num_layers: int
    }
    
    class "Head" {
        +ISTFTHead
        -n_fft: int
        -hop_length: int
        -padding: string
    }
    
    "WavTokenizer" *-- "Feature Extractor"
    "WavTokenizer" *-- "Backbone"
    "WavTokenizer" *-- "Head"
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-65](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-65]()

## Training Execution

Once your dataset and configuration are ready, you can start the training process.

### Launch Training

From the root of the repository:

```bash
cd ./WavTokenizer
python train.py fit --config ./configs/your_config.yaml
```

Where `your_config.yaml` is the path to your modified configuration file.

Sources: [README.md:144-147]()

### Monitoring Training Progress

WavTokenizer uses PyTorch Lightning with TensorBoard for training monitoring. You can track:

- Training and validation loss
- Audio quality metrics (UTMOS, PESQ, periodicity)
- Gradient norms
- Learning rates

To view training progress:

```bash
tensorboard --logdir ./path/to/save_dir
```

Where `save_dir` is the path specified in your configuration.

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:67-93]()

### Training Flow

The training process uses a GAN-based approach with both generator and discriminator components:

```mermaid
flowchart LR
    A["Audio Input"] --> B["Feature Extraction"]
    B --> C["WavTokenizer Model"]
    C --> D["Audio Output"]
    
    D --> E["Discriminators"]
    A --> E
    
    E --> F["Discriminator<br>Loss"]
    F --> G["Generator<br>Update"]
    
    D --> H["Mel-Spectrogram<br>Loss"]
    A --> H
    
    H --> G
    G --> C
    
    subgraph "Evaluation Metrics"
        I["UTMOS"]
        J["PESQ"]
        K["Periodicity"]
    end
    
    D --> I & J & K
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:23-33]()

## Multi-GPU Training

WavTokenizer supports distributed training with multiple GPUs. The configuration files provided use the 'ddp' (Distributed Data Parallel) strategy from PyTorch Lightning.

To use multiple GPUs:

1. Set the `devices` parameter in the configuration file to list the GPU indices you want to use
2. Ensure the `strategy` parameter is set to `ddp`
3. Adjust the `batch_size` accordingly (total batch size will be batch_size × number of GPUs)

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:90-92]()

## Resuming Training

To resume training from a checkpoint:

1. Set `resume: true` in the configuration file
2. Specify the `resume_config` path to the original configuration
3. Specify the `resume_model` path to the checkpoint you want to resume from

```yaml
resume: true
resume_config: ./path/to/original/config.yaml
resume_model: ./path/to/checkpoint.ckpt
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:35-37]()

## Training Resources Required

Training WavTokenizer models requires significant computational resources:

- **Small models (40 tokens/s or 75 tokens/s)**:
  - 8 GPUs with 24GB+ memory each recommended
  - 1-2 days of training on a modern multi-GPU system

- **Medium/Large models**:
  - 8+ GPUs with 40GB+ memory each recommended
  - Significantly larger datasets (10,000+ hours for medium, 80,000+ hours for large)
  - 1-2 weeks of training time

The configuration files are set up for 2 million steps by default, which balances quality with training time.

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:87-93](), [README.md:114-124]()

## Training Different Model Variants

WavTokenizer offers several model variants with different capabilities:

| Model Type | Token Rate | Training Data Size | Application Domain |
|------------|------------|---------------------|-------------------|
| Small      | 40 tokens/s| 100-1000 hours     | Speech only       |
| Small      | 75 tokens/s| 100-1000 hours     | Speech only       |
| Medium     | 75 tokens/s| ~10,000 hours      | Speech, Audio, Music |
| Large      | 40 tokens/s| ~80,000 hours      | Speech, Audio, Music |
| Large      | 75 tokens/s| ~80,000 hours      | Speech, Audio, Music |

To train different variants:
1. Select the appropriate base configuration (40 tokens/s or 75 tokens/s)
2. Adjust model size parameters if needed (dimensions, layer count)
3. Prepare sufficient training data for your target domain

Sources: [README.md:114-124]()

## Best Practices

1. **Start with small models**: Begin with small model variants to validate your training setup before scaling up.

2. **Validate your data**: Ensure your audio data is high-quality and properly formatted.

3. **Monitor loss curves**: If the discriminator loss quickly goes to zero, adjust the loss coefficients.

4. **Checkpoint frequently**: Save models regularly as training can take several days.

5. **Evaluate intelligently**: Use the provided metrics (UTMOS, PESQ, periodicity) to select the best model.

6. **Hardware considerations**: Use high-end GPUs with sufficient memory; A100/H100 GPUs are ideal.

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:77-83]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml)
- [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml)

</details>



This page provides an in-depth technical explanation of the WavTokenizer system, focusing on the underlying mechanisms and components that enable efficient audio tokenization and reconstruction. For practical usage instructions, see [Usage Guide](#3), and for high-level architecture, see [System Architecture](#2).

## Core Technical Framework

WavTokenizer's architecture is designed to efficiently encode audio into discrete tokens and reconstruct audio from these tokens. The system operates at two primary token rates: 40 tokens per second (framerate=600) and 75 tokens per second (framerate=320), with various model sizes optimized for different applications.

```mermaid
flowchart TD
    subgraph "WavTokenizer Technical Framework"
        A["Raw Audio"] --> B["EncodecFeatures\n(Feature Extraction)"]
        B --> C["Vector Quantization\n(4096 bins, 200 clusters)"]
        C --> D["Discrete Tokens\n(40-75 tokens/s)"]
        
        D --> E["codes_to_features()\n(Token to Feature Conversion)"]
        B --> F["Features\n(Continuous Representation)"]
        
        F --> G["VocosBackbone\n(Feature Processing)"]
        E --> G
        
        G --> H["ISTFTHead\n(Audio Reconstruction)"]
        H --> I["Reconstructed Audio"]
    end
```

Sources: [README.md:60-76](https://github.com/jishengpeng/WavTokenizer), [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-65]()

## Audio Tokenization Process

The tokenization process transforms raw audio waveforms into discrete tokens that can be efficiently processed by language models while retaining sufficient information for high-quality reconstruction.

```mermaid
sequenceDiagram
    participant Audio as "Raw Audio (24kHz)"
    participant Encoder as "EncodecFeatures"
    participant VQ as "Vector Quantization"
    participant Tokens as "Discrete Tokens"
    participant Decoder as "Decoder Pipeline"
    
    Audio->>Encoder: encode_infer()
    Note over Encoder: Extract features via<br>Encodec backbone
    Encoder->>VQ: Apply quantization
    Note over VQ: 4096 bins<br>200 k-means clusters
    VQ->>Tokens: Generate discrete tokens
    Note over Tokens: Token rate:<br>40 or 75 tokens/second
    
    Tokens->>Decoder: codes_to_features()
    Note over Decoder: Convert tokens back<br>to continuous features
    Decoder->>Audio: decode()
    Note over Audio: Reconstructed audio<br>at 24kHz
```

Sources: [README.md:74-76](), [README.md:100-111](), [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-49]()

## Feature Extraction System

The feature extraction system in WavTokenizer is based on the `EncodecFeatures` class, which leverages the Encodec model to extract meaningful features from audio signals.

### EncodecFeatures Technical Implementation

```mermaid
classDiagram
    class EncodecFeatures {
        -encodec_model : str
        -bandwidths : list
        -train_codebooks : bool
        -num_quantizers : int
        -downsamples : list
        -vq_bins : int
        -vq_kmeans : int
        +forward(audio, bandwidth_id)
    }
    
    EncodecFeatures --> "Encodec Model" : uses
    EncodecFeatures --> "Vector Quantization" : applies
    
    class "Vector Quantization" {
        -bins : int
        -kmeans_clusters : int
        +quantize(features)
    }
    
    class "Encodec Model" {
        +extract_features(audio)
    }
```

The EncodecFeatures component uses the following key parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| encodec_model | encodec_24khz | Base model for feature extraction |
| bandwidths | [6.6, 6.6, 6.6, 6.6] | Bandwidth settings for different quality levels |
| num_quantizers | 1 | Number of quantizers used |
| vq_bins | 4096 | Number of discrete bins in vector quantization |
| vq_kmeans | 200 | Number of k-means clusters for token reduction |
| downsamples | [6,5,5,4] or [8,5,4,2] | Downsampling factors for different frame rates |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-49](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-49]()

## Model Architecture Details

WavTokenizer's model architecture consists of two main components: the backbone network for processing features and the head component for reconstructing audio.

### VocosBackbone

```mermaid
flowchart TD
    subgraph "VocosBackbone Architecture"
        A["Input Features\n(512 channels)"] --> B["Attention Layers\n(12 layers)"]
        B --> C["Processed Features\n(768 dimensions)"]
        
        subgraph "Layer Architecture"
            D["AdaNorm\n(4 embeddings)"] --> E["Self-Attention"]
            E --> F["Feed Forward Network\n(intermediate_dim=2304)"]
        end
    end
```

The VocosBackbone component takes feature vectors and processes them through multiple attention layers with the following specifications:

| Parameter | Value | Description |
|-----------|-------|-------------|
| input_channels | 512 | Dimensionality of input feature vectors |
| dim | 768 | Internal representation dimensionality |
| intermediate_dim | 2304 | Dimensionality of intermediate representations in feed-forward networks |
| num_layers | 12 | Number of attention layers |
| adanorm_num_embeddings | 4 | Number of adaptive normalization embeddings |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:50-57](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:50-57]()

### ISTFTHead

The ISTFTHead component converts processed features back into the time domain using an Inverse Short-Time Fourier Transform (ISTFT):

```mermaid
flowchart LR
    subgraph "ISTFTHead Processing"
        A["Processed Features\n(768 dimensions)"] --> B["Feature Projection"]
        B --> C["ISTFT\n(n_fft, hop_length)"]
        C --> D["Audio Waveform"]
    end
```

The ISTFT parameters differ based on the frame rate:

| Frame Rate | n_fft | hop_length | Description |
|------------|-------|------------|-------------|
| 40 tokens/s | 2400 | 600 | ISTFT parameters for 40 tokens/second models |
| 75 tokens/s | 1280 | 320 | ISTFT parameters for 75 tokens/second models |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:59-65](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:59-65]()

## Training Methodology

WavTokenizer uses a GAN-based training methodology with multiple loss functions to optimize both audio quality and perceptual characteristics.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Audio Batch\n(24kHz, 3s segments)"] --> B["EncodecFeatures"]
        B --> C["Tokens & Features"]
        C --> D["VocosBackbone"]
        D --> E["ISTFTHead"]
        E --> F["Reconstructed Audio"]
        
        G["Original Audio"] --> H["Loss Calculation"]
        F --> H
        
        subgraph "Loss Components"
            I["Mel Loss\n(coeff=45)"] --> H
            J["MRD Loss\n(coeff=1.0)"] --> H
            K["Feature Matching Loss"] --> H
        end
        
        H --> L["Optimizer Update"]
        L --> M["Model Parameters"]
    end
```

The training system uses the following key components:

1. **Data Processing**:
   - Audio sampled at 24kHz
   - 3-second segments (72,000 samples)
   - Batch sizes of 40 for training and 5 for validation

2. **Loss Functions**:
   - Mel-spectrogram loss (coefficient = 45)
   - Multi-Resolution Discriminator (MRD) loss (coefficient = 1.0)
   - Feature matching loss

3. **Optimization**:
   - Initial learning rate: 2e-4
   - Training steps: 2,000,000 (including both generator and discriminator steps)
   - Distributed training across 8 GPUs using DDP (Distributed Data Parallel)

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:22-34](), [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:86-93]()

## Model Evaluation Metrics

WavTokenizer includes automatic evaluation using several metrics to assess the quality of audio reconstruction:

```mermaid
flowchart LR
    subgraph "Evaluation System"
        A["Reconstructed Audio"] --> B["UTMOS\n(Speech Quality)"]
        A --> C["PESQ\n(Speech Quality)"]
        A --> D["Periodicity\n(Acoustic Stability)"]
        
        B & C & D --> E["Overall Quality Assessment"]
    end
```

| Metric | Purpose | Implementation |
|--------|---------|----------------|
| UTMOS | Measures speech quality using UTMOS methodology | Set via `evaluate_utmos: true` |
| PESQ | Perceptual Evaluation of Speech Quality | Set via `evaluate_pesq: true` |
| Periodicity | Evaluates stability and naturalness of acoustic patterns | Set via `evaluate_periodicty: true` |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:30-33](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:30-33]()

## API Interface

The WavTokenizer system provides a clean API interface for encoding, decoding, and working with discrete tokens:

```mermaid
classDiagram
    class WavTokenizer {
        +from_pretrained0802(config_path, model_path)
        +encode_infer(wav, bandwidth_id)
        +decode(features, bandwidth_id)
        +codes_to_features(audio_tokens)
    }
    
    WavTokenizer --> EncodecFeatures : uses
    WavTokenizer --> VocosBackbone : uses
    WavTokenizer --> ISTFTHead : uses
    
    class EncodecFeatures {
        +forward(audio, bandwidth_id)
    }
    
    class VocosBackbone {
        +forward(features)
    }
    
    class ISTFTHead {
        +forward(processed_features)
    }
```

The API provides the following key methods:

| Method | Purpose | Parameters | Return Value |
|--------|---------|------------|--------------|
| `from_pretrained0802` | Loads a pre-trained model | `config_path`, `model_path` | WavTokenizer instance |
| `encode_infer` | Encodes audio into features and tokens | `wav`, `bandwidth_id` | `(features, discrete_code)` |
| `decode` | Reconstructs audio from features | `features`, `bandwidth_id` | Reconstructed audio |
| `codes_to_features` | Converts discrete tokens to features | `audio_tokens` | Features for decoding |

Sources: [README.md:66-76](), [README.md:100-112]()

## Available Model Variants

WavTokenizer provides several model variants optimized for different use cases:

| Model Name | Token Rate | Domain | Description |
|------------|------------|--------|-------------|
| WavTokenizer-small | 40 or 75 tokens/s | Speech | Smallest model, trained on LibriTTS |
| WavTokenizer-medium | 75 tokens/s | Speech, Audio, Music | Medium-sized model, trained on 10,000 hours of data |
| WavTokenizer-large | 40 or 75 tokens/s | Speech, Audio, Music | Largest model, trained on 80,000 hours of data |

Each model offers different trade-offs between token rate, audio quality, and domain coverage. The models are configured with the parameters outlined in the earlier sections.

Sources: [README.md:117-123]()

For more specific details about Feature Extraction, Discriminator System, Training Pipeline, and Configuration Options, please refer to their dedicated pages: [Feature Extraction](#4.1), [Discriminator System](#4.2), [Training Pipeline](#4.3), and [Configuration Options](#4.4).

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder/__pycache__/feature_extractors.cpython-310.pyc](decoder/__pycache__/feature_extractors.cpython-310.pyc)
- [decoder/__pycache__/feature_extractors.cpython-38.pyc](decoder/__pycache__/feature_extractors.cpython-38.pyc)

</details>



This document provides a technical explanation of the feature extraction components within the WavTokenizer system. Feature extraction is the first stage in the audio processing pipeline, responsible for converting raw audio waveforms into a feature representation that can be tokenized and processed effectively.

## 1. Overview of Feature Extraction

Feature extraction in WavTokenizer serves to transform raw audio waveforms into meaningful representations that capture the essential characteristics of the audio signal. The system primarily uses a specialized feature extraction mechanism based on Encodec features, which creates efficient intermediate representations that support both tokenization and reconstruction.

```mermaid
flowchart TD
    A["Raw Audio (Waveform)"] --> B["Feature Extractor"]
    B --> C["Feature Representation"]
    C --> D["Discrete Codes (Tokens)"]
    C --> E["Decoder Input (Reconstruction)"]
    
    subgraph "Feature Extraction Process"
        B
    end
    
    subgraph "Downstream Processing"
        D
        E
    end
```

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc](), [decoder/__pycache__/feature_extractors.cpython-38.pyc]()

## 2. Feature Extractor Architecture

The feature extraction system employs an object-oriented design with a base class and specialized implementations. This design allows for different feature extraction strategies while maintaining a consistent interface.

### 2.1 Class Hierarchy

```mermaid
classDiagram
    class "FeatureExtractor" {
        +forward(audio: Tensor) Tensor
    }
    
    class "MelSpectrogramFeatures" {
        -mel_spec: torchaudio.transforms.MelSpectrogram
        -padding: str
        +__init__(sample_rate, n_fft, hop_length, n_mels, padding)
        +forward(audio: Tensor) Tensor
    }
    
    class "EncodecFeatures" {
        -encodec: EncodecModel
        -bandwidths: List
        -frame_rate: int
        +__init__(encodec_model, bandwidths, train_codebooks)
        +forward(audio: Tensor, bandwidth_id: int) Tuple[Tensor, Tensor, Tensor]
        +infer(audio: Tensor, bandwidth_id: int) Tuple[Tensor, Tensor, Tensor]
    }
    
    FeatureExtractor <|-- MelSpectrogramFeatures
    FeatureExtractor <|-- EncodecFeatures
```

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc:9-20](), [decoder/__pycache__/feature_extractors.cpython-38.pyc:9-20]()

### 2.2 Base FeatureExtractor Class

The `FeatureExtractor` class serves as an abstract base class that defines the interface for all feature extractors. It declares a `forward` method that subclasses must implement, which takes audio input and produces feature representations.

```python
class FeatureExtractor(nn.Module):
    """Base class for feature extractors."""
    
    def forward(self, audio: torch.Tensor) -> torch.Tensor:
        """
        Extract features from the given audio.
        
        Args:
            audio (Tensor): Input audio waveform.
            
        Returns:
            Tensor: Extracted features of shape (B, C, L), where B is the batch size,
                   C denotes output features, and L is the sequence length.
        """
        raise NotImplementedError("Subclasses must implement the forward method.")
```

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc:9-20](), [decoder/__pycache__/feature_extractors.cpython-38.pyc:9-20]()

## 3. Encodec Feature Extraction

The primary feature extractor used in WavTokenizer is `EncodecFeatures`, which leverages the Encodec model to extract rich audio representations and discrete tokens.

### 3.1 EncodecFeatures Architecture

```mermaid
flowchart LR
    A["Raw Audio"] --> B["EncodecFeatures"]
    
    subgraph "EncodecFeatures"
        B1["Encodec Encoder"]
        B2["Vector Quantizer"]
        B3["Encodec Decoder"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> C["Quantized Features"]
    B2 --> D["Discrete Codes"]
    B2 --> E["Quantization Penalty"]
    
    style B1 fill:white
    style B2 fill:white
    style B3 fill:white
```

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc:38-82](), [decoder/__pycache__/feature_extractors.cpython-38.pyc:38-82]()

### 3.2 Implementation Details

The `EncodecFeatures` class implements advanced audio feature extraction using the Encodec model:

1. **Initialization**: 
   - Takes parameters for model type (`encodec_24khz`), bandwidths, and training configuration
   - Creates SEANet encoder and decoder components
   - Configures a ResidualVectorQuantizer with specified parameters

2. **Feature Extraction Process**:
   - The `forward` method processes audio through the Encodec encoder
   - Vector quantization converts continuous features to discrete codes
   - Returns quantized features, discrete codes, and quantization penalty

3. **Key Parameters**:
   - `bandwidths`: List of bandwidth settings (typically `[1.5, 3.0, 6.0, 12.0]`)
   - `train_codebooks`: Boolean flag to enable/disable quantizer training
   - `bandwidth_id`: Index to select which bandwidth to use during inference

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc:38-82](), [decoder/__pycache__/feature_extractors.cpython-38.pyc:38-82]()

### 3.3 Forward Method

The core feature extraction function in `EncodecFeatures` is the `forward` method:

```python
def forward(self, audio: torch.Tensor, bandwidth_id: int) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    if self.training:
        self.encodec.train()
    
    # Add a dimension if needed (B, T) -> (B, 1, T)
    emb = audio.unsqueeze(1)
    
    # Process through encodec
    q_res = self.encodec(emb, bandwidth=self.bandwidths[bandwidth_id])
    
    # Extract results
    quantized = q_res.quantized  # Quantized features
    codes = q_res.codes          # Discrete tokens
    commit_loss = q_res.penalty  # Quantization penalty
    
    return quantized, codes, commit_loss
```

This method produces three outputs:
1. `quantized`: Continuous features after quantization, used for audio reconstruction
2. `codes`: Discrete tokens representing the audio, used for tokenization
3. `commit_loss`: Quantization penalty, used during training

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc:71-77](), [decoder/__pycache__/feature_extractors.cpython-38.pyc:66-77]()

## 4. Mel-Spectrogram Feature Extraction

WavTokenizer also includes a Mel-spectrogram-based feature extractor that transforms audio into frequency-domain representations using Mel filter banks.

### 4.1 MelSpectrogramFeatures Implementation

The `MelSpectrogramFeatures` class implements mel-spectrogram extraction:

```mermaid
flowchart LR
    A["Raw Audio"] --> B["Padding (if center)"]
    B --> C["torchaudio.transforms.MelSpectrogram"]
    C --> D["Log Scaling (safe_log)"]
    D --> E["Mel-Spectrogram Features"]
```

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc:23-35](), [decoder/__pycache__/feature_extractors.cpython-38.pyc:23-35]()

### 4.2 Key Parameters

The `MelSpectrogramFeatures` class accepts several parameters that affect the time-frequency resolution and characteristics of the extracted features:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sample_rate` | Audio sampling rate in Hz | 24000 |
| `n_fft` | FFT window size | 1024 |
| `hop_length` | Step size between windows | 256 |
| `n_mels` | Number of Mel bands | 100 |
| `padding` | Padding mode ('center' or 'same') | 'center' |

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc:23-35](), [decoder/__pycache__/feature_extractors.cpython-38.pyc:23-35]()

## 5. Integration with WavTokenizer

Feature extraction is a critical first step in the WavTokenizer pipeline, serving as the bridge between raw audio and the tokenization process.

```mermaid
flowchart LR
    A["Audio Input"] --> B["WavTokenizer.encode_infer()"]
    B --> C["EncodecFeatures.forward()"]
    C --> D["Quantized Features"]
    C --> E["Discrete Codes (Tokens)"]
    
    D --> F["WavTokenizer.decode()"]
    E --> G["WavTokenizer.codes_to_features()"]
    G --> F
    F --> H["Reconstructed Audio"]
```

### 5.1 Feature Extraction in the Processing Pipeline

1. **Encoding Stage**:
   - Raw audio is input to `WavTokenizer.encode_infer()`
   - The method uses `EncodecFeatures` to extract features and discrete codes
   - Feature extraction operates at either 40 or 75 tokens per second (configurable)

2. **Decoding Stage**:
   - During reconstruction, either:
     - Discrete codes are converted back to features using `codes_to_features()`
     - Or features are used directly if available
   - The features are then processed by the decoder to reconstruct audio

3. **Training Process**:
   - During training, features are extracted from audio segments
   - Both the features and quantization penalty are used in the training objective
   - The system learns to optimize both tokenization quality and reconstruction fidelity

Sources: [decoder/__pycache__/feature_extractors.cpython-310.pyc](), [decoder/__pycache__/feature_extractors.cpython-38.pyc]()

## 6. Summary

The feature extraction system in WavTokenizer provides a flexible framework for transforming raw audio into representations suitable for tokenization and reconstruction. The primary implementation, `EncodecFeatures`, leverages the Encodec model to generate both continuous features and discrete codes, enabling the efficient low-token-rate representation that is central to WavTokenizer's design.

Key points:
- Feature extraction operates at frame rates of approximately 40-75 tokens per second
- The system uses vector quantization to create discrete tokens from continuous audio features
- Both mel-spectrogram and Encodec-based feature extractors are available
- The extracted features maintain sufficient information for high-quality audio reconstruction

For information about the discriminator system used during training, see [Discriminator System](#4.2). For details on the complete training pipeline, see [Training Pipeline](#4.3).

---

# Page: Discriminator System

# Discriminator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder/__pycache__/discriminator_dac.cpython-310.pyc](decoder/__pycache__/discriminator_dac.cpython-310.pyc)
- [decoder/__pycache__/discriminators.cpython-310.pyc](decoder/__pycache__/discriminators.cpython-310.pyc)

</details>



## Purpose and Overview

This document details the discriminator architecture used in WavTokenizer's training pipeline. The discriminator system provides adversarial feedback to the generator, enabling the model to produce high-quality audio reconstructions with realistic characteristics. This system is based on GAN (Generative Adversarial Network) principles, employing specialized discriminators that analyze audio signals from multiple perspectives.

For information about how these discriminators are integrated into the complete training process, see [Training Pipeline](#4.3).

## Architecture Overview

```mermaid
flowchart TB
    subgraph "Discriminator System"
        direction TB
        DAC["DACDiscriminator"]
        
        subgraph "MPD Components"
            MPD["MultiPeriodDiscriminator"]
            DP1["DiscriminatorP (period=2)"]
            DP2["DiscriminatorP (period=3)"]
            DP3["DiscriminatorP (period=5)"]
            DP4["DiscriminatorP (period=7)"]
            DP5["DiscriminatorP (period=11)"]
        end
        
        subgraph "MRD Components"
            MRD["MultiResolutionDiscriminator"]
            DR1["DiscriminatorR (n_fft=2048)"]
            DR2["DiscriminatorR (n_fft=1024)"]
            DR3["DiscriminatorR (n_fft=512)"]
        end
        
        DAC --> MPD
        DAC --> MRD
        MPD --> DP1 & DP2 & DP3 & DP4 & DP5
        MRD --> DR1 & DR2 & DR3
    end
    
    Audio["Audio Input"] --> DAC
    DAC --> Scores["Discrimination Scores"]
    DAC --> Features["Feature Maps"]
    Features --> GenLoss["Feature Matching Loss"]
    Scores --> AdvLoss["Adversarial Loss"]
```

Sources: [decoder/__pycache__/discriminator_dac.cpython-310.pyc](), [decoder/__pycache__/discriminators.cpython-310.pyc]()

## Major Discriminator Components

WavTokenizer employs two main types of discriminators:

1. **Multi-Period Discriminator (MPD)**: Analyzes audio in the time domain at different periods
2. **Multi-Resolution Discriminator (MRD)**: Analyzes audio in the frequency domain at different resolutions

These complementary approaches allow the system to evaluate both temporal and spectral characteristics of the generated audio.

### Multi-Period Discriminator (MPD)

```mermaid
flowchart LR
    subgraph "MultiPeriodDiscriminator"
        direction LR
        Input["Audio Input"] --> Reshape["Reshape by Period"]
        Reshape --> Conv["Convolutional Layers"]
        Conv --> Features["Feature Maps"]
        Features --> Scores["Discrimination Scores"]
        
        subgraph "Implementation Details"
            C1["5 Conv Layers (1→32→128→512→1024→1)"]
            P1["Periods: 2, 3, 5, 7, 11"]
            Pad["pad_to_period() Method"]
        end
    end
```

The Multi-Period Discriminator reshapes the input waveform according to different period values (2, 3, 5, 7, 11), enabling it to capture temporal patterns at varying time scales. Each period-specific discriminator contains the same convolutional architecture but analyzes the audio with different temporal perspectives.

Key features:
- Uses 5 discriminators with different periods
- Each discriminator has 5 convolutional layers
- Applies leaky ReLU activation (α=0.1)
- Supports conditional input through embedding layers (optional)

Sources: [decoder/__pycache__/discriminator_dac.cpython-310.pyc:24-52](), [decoder/__pycache__/discriminators.cpython-310.pyc:9-64]()

### Multi-Resolution Discriminator (MRD)

```mermaid
flowchart LR
    subgraph "MultiResolutionDiscriminator"
        direction LR
        Input["Audio Input"] --> STFT["STFT with Different Window Sizes"]
        STFT --> Spectro["Magnitude Spectrogram"]
        Spectro --> Conv["Convolutional Layers"]
        Conv --> Features["Feature Maps"]
        Features --> Scores["Discrimination Scores"]
        
        subgraph "Implementation Details"
            F1["n_fft: 2048, 1024, 512"]
            H1["hop_length: n_fft/4"]
            C2["5 Conv Layers (1→32→128→512→1024→1)"]
        end
    end
```

The Multi-Resolution Discriminator converts the audio to the frequency domain using Short-Time Fourier Transform (STFT) with different window sizes. This approach enables the discriminator to assess spectral characteristics at varying frequency resolutions.

Key features:
- Uses 3 discriminators with different FFT sizes (2048, 1024, 512)
- Each discriminator applies STFT to convert audio to magnitude spectrograms
- Processes spectrograms through 5 convolutional layers
- Supports conditional input through embedding layers (optional)

Sources: [decoder/__pycache__/discriminator_dac.cpython-310.pyc:74-123](), [decoder/__pycache__/discriminators.cpython-310.pyc:65-111]()

## Combined Discriminator Architecture (DACDiscriminator)

The DACDiscriminator class serves as a wrapper that combines both MPD and MRD components into a unified architecture:

```mermaid
classDiagram
    class DACDiscriminator {
        +discriminators: ModuleList
        +__init__(rates, periods, fft_sizes, sample_rate, bands)
        +preprocess(y)
        +forward(x)
    }
    
    class MultiPeriodDiscriminator {
        +discriminators: ModuleList
        +__init__(periods, num_embeddings)
        +forward(y, y_hat, bandwidth_id)
    }
    
    class DiscriminatorP {
        +period: int
        +convs: ModuleList
        +conv_post: Conv1d
        +emb: Embedding
        +__init__(period, num_embeddings)
        +pad_to_period(x)
        +forward(x, cond_embedding_id)
    }
    
    class MultiResolutionDiscriminator {
        +discriminators: ModuleList
        +__init__(resolutions, num_embeddings)
        +forward(y, y_hat, bandwidth_id)
    }
    
    class DiscriminatorR {
        +resolution: Tuple
        +convs: ModuleList
        +conv_post: Conv2d
        +emb: Embedding
        +__init__(resolution, channels, kernel_size, num_embeddings)
        +spectrogram(x)
        +forward(x, cond_embedding_id)
    }
    
    DACDiscriminator --> MultiPeriodDiscriminator
    DACDiscriminator --> MultiResolutionDiscriminator
    MultiPeriodDiscriminator --> DiscriminatorP
    MultiResolutionDiscriminator --> DiscriminatorR
```

This consolidated architecture provides a comprehensive evaluation framework that captures both temporal and spectral aspects of the audio, with the following features:

- Configurable number of discriminators for both MPD and MRD
- Signal preprocessing and normalization
- Efficient feature extraction for loss calculation
- Support for conditional generation through embedding IDs

Sources: [decoder/__pycache__/discriminator_dac.cpython-310.pyc:133-148]()

## Discriminator Integration in Training

```mermaid
flowchart TB
    RealAudio["Real Audio"] --> Disc["Discriminator System"]
    GenAudio["Generated Audio"] --> Disc
    
    Disc --> RealScores["Real Scores"]
    Disc --> FakeScores["Fake Scores"]
    Disc --> RealFeatures["Real Feature Maps"]
    Disc --> FakeFeatures["Fake Feature Maps"]
    
    RealScores & FakeScores --> DiscLoss["Discriminator Loss"]
    FakeScores --> GenAdvLoss["Generator Adversarial Loss"]
    RealFeatures & FakeFeatures --> FMatchLoss["Feature Matching Loss"]
    
    GenAdvLoss & FMatchLoss --> GenLoss["Total Generator Loss"]
    
    DiscLoss --> UpdateDisc["Update Discriminators"]
    GenLoss --> UpdateGen["Update Generator"]
```

The discriminator system produces two main types of outputs during training:

1. **Discrimination Scores**: Binary classification outputs indicating whether input audio is real or fake
2. **Feature Maps**: Intermediate layer activations that capture audio characteristics at multiple levels of abstraction

These outputs are used to compute:

- **Adversarial Loss**: Pushes the generator to produce samples that can fool the discriminator
- **Feature Matching Loss**: Encourages the generator to match the statistical properties of real audio at multiple feature levels

Sources: [decoder/__pycache__/discriminator_dac.cpython-310.pyc:145-148](), [decoder/__pycache__/discriminators.cpython-310.pyc:27-33](), [decoder/__pycache__/discriminators.cpython-310.pyc:80-86]()

## Configuration Options

The discriminator system provides multiple configuration options to adapt it for different use cases:

| Parameter | Description | Default Values |
|-----------|-------------|----------------|
| `periods` | Time periods for MPD | `[2, 3, 5, 7, 11]` |
| `fft_sizes` | FFT window sizes for MRD | `[2048, 1024, 512]` |
| `sample_rate` | Audio sampling rate in Hz | `24000` |
| `hop_factor` | Ratio of hop length to window length for STFT | `0.25` |
| `num_embeddings` | Number of conditional embeddings (if using conditional generation) | `None` (unconditional) |
| `bands` | Frequency bands for MRD | Various bands from 0 to 1.0 |

These configuration options allow researchers to adapt the discriminator system for different audio domains (speech, music, general audio) and quality requirements.

Sources: [decoder/__pycache__/discriminator_dac.cpython-310.pyc:133-137](), [decoder/__pycache__/discriminators.cpython-310.pyc:12-19](), [decoder/__pycache__/discriminators.cpython-310.pyc:66-73]()

## Implementation Details

The discriminator implementation relies on several key techniques:

1. **Weight Normalization**: Applied to convolutional layers to stabilize training
2. **Leaky ReLU Activation**: Used with a slope of 0.1 to prevent vanishing gradients
3. **Feature Extraction**: Multiple intermediate layers extract features at different levels of abstraction
4. **Preprocessing**: Normalization is applied to ensure stable training

### Code Structure

The discriminator system is implemented in two parallel files:
- `discriminator_dac.py`: Contains the DAC (Discrete Audio Codec) variant of discriminators
- `discriminators.py`: Contains standard discriminator implementations

The system uses PyTorch's neural network modules and can be easily integrated into training loops with different loss functions and optimizer configurations.

Sources: [decoder/__pycache__/discriminator_dac.cpython-310.pyc:13-22](), [decoder/__pycache__/discriminators.cpython-310.pyc:2-7]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml)
- [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml)
- [decoder/__pycache__/experiment.cpython-310.pyc](decoder/__pycache__/experiment.cpython-310.pyc)

</details>



This document provides a comprehensive technical explanation of the WavTokenizer training pipeline. It covers the data flow, model components initialization, training and validation processes, loss functions, and evaluation metrics used to train the WavTokenizer model. For information about inference with a trained model, see [Inference](#3.2).

## 1. Training Pipeline Overview

The WavTokenizer training pipeline follows a GAN-based approach where both a generator and discriminator networks are trained in an adversarial manner. The generator aims to reconstruct high-quality audio from discrete tokens, while the discriminators evaluate the audio quality from different perspectives.

```mermaid
flowchart TB
    subgraph "Training Pipeline Flow"
        A["Audio Data"] --> B["Data Module (VocosDataModule)"]
        B --> C["Audio Preprocessing"]
        C --> D["Feature Extraction (EncodecFeatures)"]
        D --> |"Features"|E["WavTokenizer Model"]
        D --> |"Discrete Codes"|E
        E --> F["Generated Audio"]
        
        F --> G1["Multi-Period Discriminator"]
        F --> G2["Multi-Resolution Discriminator"]
        A --> G1
        A --> G2
        
        G1 --> H["Generator Losses"]
        G2 --> H
        H --> I["Optimizer Update"]
        I --> E
    end
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:1-94](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:1-94]()

## 2. Data Preparation and Configuration

### 2.1 Data Module

WavTokenizer uses the `VocosDataModule` class for data handling, which prepares batches of audio segments for training and validation.

```mermaid
classDiagram
    class VocosDataModule {
        +train_params
        +val_params
        +setup()
        +train_dataloader()
        +val_dataloader()
    }
    
    class DataParams {
        +filelist_path: String
        +sampling_rate: Int
        +num_samples: Int
        +batch_size: Int
        +num_workers: Int
    }
    
    VocosDataModule --> "2" DataParams: contains
```

Key data configuration parameters:
- **Audio Format**: 24kHz sampling rate
- **Segment Length**: 3 seconds (72,000 samples)
- **Training Batch Size**: 40
- **Validation Batch Size**: 5
- **Workers**: 8 data loading workers

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:3-18](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:3-18]()

## 3. Model Architecture and Components

The WavTokenizer model consists of three main components:

```mermaid
classDiagram
    class WavTokenizer {
        +feature_extractor
        +backbone
        +head
        +forward(audio_input)
        +training_step(batch, batch_idx, optimizer_idx)
        +validation_step(batch, batch_idx)
    }
    
    class EncodecFeatures {
        +encodec_model: String
        +bandwidths: List[Float]
        +num_quantizers: Int
        +dowmsamples: List[Int]
        +vq_bins: Int
        +vq_kmeans: Int
        +forward(audio)
    }
    
    class VocosBackbone {
        +input_channels: Int
        +dim: Int
        +intermediate_dim: Int
        +num_layers: Int
        +adanorm_num_embeddings: Int
        +forward(features)
    }
    
    class ISTFTHead {
        +dim: Int
        +n_fft: Int
        +hop_length: Int
        +padding: String
        +forward(features)
    }
    
    WavTokenizer --> EncodecFeatures: uses
    WavTokenizer --> VocosBackbone: uses
    WavTokenizer --> ISTFTHead: uses
```

### 3.1 Feature Extractor

The feature extractor uses `EncodecFeatures` with the following configuration:
- **Encodec Model**: encodec_24khz
- **Bandwidths**: [6.6, 6.6, 6.6, 6.6]
- **Quantizers**: 1
- **Downsamples**:
  - 40 Hz frame rate: [6, 5, 5, 4]
  - 75 Hz frame rate: [8, 5, 4, 2]
- **Vector Quantization Bins**: 4096
- **K-means Clusters**: 200

### 3.2 Backbone Model

The backbone processes the extracted features:
- **Input Channels**: 512
- **Hidden Dimension**: 768
- **Intermediate Dimension**: 2304
- **Layers**: 12
- **AdaNorm Embeddings**: 4

### 3.3 Reconstruction Head

The head converts processed features back to audio:
- **Dimension**: 768
- **FFT Size**:
  - 40 Hz frame rate: 2400
  - 75 Hz frame rate: 1280
- **Hop Length**:
  - 40 Hz frame rate: 600
  - 75 Hz frame rate: 320
- **Padding**: same

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-66](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-66]()

## 4. Training Process

The training follows a GAN-based approach using PyTorch Lightning. The process alternates between training the discriminator and the generator.

```mermaid
sequenceDiagram
    participant D as Discriminator
    participant G as Generator
    participant O as Optimizer
    
    Note over D,G: Alternating Training
    
    G->>G: Process audio batch
    G->>G: Generate reconstructed audio
    G->>D: Pass real and generated audio
    
    alt Discriminator Training (optimizer_idx=0)
        D->>D: Compute discriminator losses
        D->>O: Update discriminator weights
    else Generator Training (optimizer_idx=1)
        D->>G: Provide feedback signals
        G->>G: Compute generator losses
        G->>O: Update generator weights
    end
    
    Note over D,G: Repeat for max_steps
```

### 4.1 Optimization

- **Learning Rate**: 2e-4 initial rate
- **Warm-up Steps**: Configurable, set to 0 in provided configs
- **Total Steps**: 2,000,000 (counting both generator and discriminator steps)
- **Optimizer**: AdamW with cosine scheduling

### 4.2 Pre-training Option

- Option to pre-train with only Mel-spectrogram loss (without GAN objective)
- Set through `pretrain_mel_steps` parameter (0 in the provided configs)

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:22-28](), [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:85-89]()

## 5. Loss Functions and Discriminators

The WavTokenizer uses a combination of reconstruction and adversarial losses.

```mermaid
flowchart LR
    subgraph "Loss Calculation"
        A["Generator Output"]
        B["Original Audio"]
        
        A --> C["Mel-Spectrogram Loss"]
        A --> D1["Multi-Period Discriminator"]
        A --> D2["Multi-Resolution Discriminator"]
        B --> D1
        B --> D2
        
        D1 --> E1["Adversarial Loss"]
        D2 --> E2["Adversarial Loss"]
        D1 --> F1["Feature Matching Loss"]
        D2 --> F2["Feature Matching Loss"]
        
        C & E1 & E2 & F1 & F2 --> G["Total Generator Loss"]
    end
```

### 5.1 Discriminators

WavTokenizer employs two types of discriminators:

- **Multi-Period Discriminator**: Analyzes the audio signal at different periodic patterns
- **Multi-Resolution Discriminator**: Analyzes the audio at different frequency resolutions

### 5.2 Loss Components

- **Mel-Spectrogram Loss**: Measures reconstruction quality in the spectral domain (coefficient: 45)
- **Adversarial Losses**: From both discriminators for realistic audio generation (coefficient: 1.0)
- **Feature Matching Loss**: Matches intermediate features from discriminators
- **Optional Mel Loss Decay**: Can be enabled to gradually reduce the impact of the Mel loss during training

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:24-27](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:24-27]()

## 6. Evaluation and Monitoring

WavTokenizer uses several metrics to evaluate the quality of generated audio during validation.

```mermaid
flowchart TB
    subgraph "Evaluation Metrics"
        A["Generated Audio"] --> B1["UTMOS Score"]
        A --> B2["PESQ Score"]
        A --> B3["Periodicity Metrics"]
        A --> B4["Mel-Spectrogram Loss"]
        
        B1 & B2 & B3 & B4 --> C["Validation Results"]
        C --> D["Model Checkpointing"]
    end
```

### 6.1 Metrics

- **UTMOS**: Measures overall speech quality
- **PESQ**: Perceptual Evaluation of Speech Quality
- **Periodicity Metrics**: Evaluates the ability to reproduce periodic signals (important for speech)
- **Mel-Spectrogram Loss**: Objective measure of reconstruction quality

### 6.2 Logging and Visualization

- **TensorBoard**: Used for logging metrics, losses, and audio examples
- **Grad Norm Callback**: Monitors gradient norms during training
- **Audio Samples**: Generated audio is logged for qualitative evaluation

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:31-33](), [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:67-83]()

## 7. Checkpointing and Distributed Training

The training pipeline is designed to save checkpoints and support distributed training across multiple GPUs.

### 7.1 Checkpointing

- **Monitoring**: Based on validation loss
- **Save Strategy**: Top 10 best models saved
- **Filename Format**: Includes epoch, step, and validation loss

### 7.2 Distributed Training

- **Strategy**: Distributed Data Parallel (DDP)
- **Hardware**: Configured for 8 GPUs
- **Logging Frequency**: Every 1000 steps

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:85-93](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:85-93]()

## 8. Training Variants

The WavTokenizer has multiple training variants based on different token rates:

| Variant | Frame Rate | Downsamples | FFT Size | Hop Length | Effective Token Rate |
|---------|------------|-------------|----------|------------|---------------------|
| Fast    | 75 Hz      | [8, 5, 4, 2]| 1280     | 320        | ~75 tokens/second   |
| Standard| 40 Hz      | [6, 5, 5, 4]| 2400     | 600        | ~40 tokens/second   |

The training procedure remains consistent across these variants, with only these configuration parameters changing to achieve different token rates.

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml)
- [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml](configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml)

</details>



This page provides a comprehensive guide to the configuration options available in WavTokenizer. These configurations control the model architecture, training process, data handling, and evaluation metrics. For information about using these configurations during training, see [Training New Models](#3.3).

## Configuration Overview

WavTokenizer uses YAML configuration files to define all aspects of the system. These configuration files are organized hierarchically, with major sections for data loading, model definition, and training parameters.

```mermaid
flowchart TD
    A["WavTokenizer Configuration"] --> B["Data Configuration"]
    A --> C["Model Configuration"]
    A --> D["Trainer Configuration"]
    A --> E["Global Settings"]
    
    C --> F["General Parameters"]
    C --> G["Feature Extractor"]
    C --> H["Backbone"]
    C --> I["Head"]
    
    D --> J["Logger Settings"]
    D --> K["Callbacks"]
    D --> L["Training Parameters"]
    
    B --> M["Training Data Params"]
    B --> N["Validation Data Params"]
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:1-94](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:1-94]()

## Global Settings

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `seed_everything` | Sets the global random seed for reproducibility | `3407` |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:1]()

## Data Configuration

The `data` section configures how audio data is loaded and processed during training and validation.

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `class_path` | The data module class to use | `decoder.dataset.VocosDataModule` |
| `train_params.filelist_path` | Path to training data file list | `./WavTokenizer/data/train/libritts_train` |
| `train_params.sampling_rate` | Audio sampling rate in Hz | `24000` |
| `train_params.num_samples` | Number of samples per audio clip | `72000` (3 seconds at 24kHz) |
| `train_params.batch_size` | Training batch size | `40` |
| `train_params.num_workers` | Number of data loading worker processes | `8` |
| `val_params` | Similar parameters for validation data | See configuration file |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:3-18]()

## Model Configuration

The `model` section defines the WavTokenizer architecture and its components.

```mermaid
flowchart TD
    A["WavTokenizer Model"] --> B["Feature Extractor\nEncodecFeatures"]
    A --> C["Backbone\nVocosBackbone"]
    A --> D["Head\nISTFTHead"]
    
    B --> B1["encodec_model: encodec_24khz"]
    B --> B2["bandwidths: [6.6, 6.6, 6.6, 6.6]"]
    B --> B3["train_codebooks: true"]
    B --> B4["num_quantizers: 1"]
    B --> B5["vq_bins: 4096"]
    B --> B6["vq_kmeans: 200"]
    B --> B7["downsamples: varies by frame rate"]
    
    C --> C1["input_channels: 512"]
    C --> C2["dim: 768"]
    C --> C3["intermediate_dim: 2304"]
    C --> C4["num_layers: 12"]
    C --> C5["adanorm_num_embeddings: 4"]
    
    D --> D1["dim: 768"]
    D --> D2["n_fft: varies by frame rate"]
    D --> D3["hop_length: varies by frame rate"]
    D --> D4["padding: same"]
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:20-65](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:20-65]()

### General Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `class_path` | The model class to use | `decoder.experiment.WavTokenizer` |
| `sample_rate` | Audio sample rate in Hz | `24000` |
| `initial_learning_rate` | Initial learning rate for optimizer | `2e-4` |
| `mel_loss_coeff` | Coefficient for mel-spectrogram loss | `45` |
| `mrd_loss_coeff` | Coefficient for multi-resolution discriminator loss | `1.0` |
| `num_warmup_steps` | Number of optimizer warmup steps | `0` |
| `pretrain_mel_steps` | Steps to pretrain with mel loss before GAN training | `0` |
| `evaluate_utmos` | Enable UTMOS evaluation metric | `true` |
| `evaluate_pesq` | Enable PESQ evaluation metric | `true` |
| `evaluate_periodicty` | Enable periodicity evaluation metric | `true` |
| `resume` | Whether to resume training from checkpoint | `false` |
| `resume_config` | Path to configuration file for resuming | Path to YAML file |
| `resume_model` | Path to model checkpoint for resuming | Path to checkpoint file |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:22-37]()

### Feature Extractor Configuration

The feature extractor is responsible for converting raw audio into feature representations and discrete tokens.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `class_path` | The feature extractor class to use | `decoder.feature_extractors.EncodecFeatures` |
| `encodec_model` | Type of Encodec model | `encodec_24khz` |
| `bandwidths` | Bandwidth settings for each layer | `[6.6, 6.6, 6.6, 6.6]` |
| `train_codebooks` | Whether to train the vector quantization codebooks | `true` |
| `num_quantizers` | Number of quantizers to use | `1` |
| `dowmsamples` | Downsampling factors for each layer | Varies by frame rate |
| `vq_bins` | Number of vector quantization bins | `4096` |
| `vq_kmeans` | Number of K-means clusters for vector quantization | `200` |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-48](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:39-48]()

### Backbone Configuration

The backbone network processes the extracted features.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `class_path` | The backbone class to use | `decoder.models.VocosBackbone` |
| `input_channels` | Number of input feature channels | `512` |
| `dim` | Hidden dimension of the model | `768` |
| `intermediate_dim` | Intermediate dimension for feed-forward layers | `2304` |
| `num_layers` | Number of transformer layers | `12` |
| `adanorm_num_embeddings` | Number of AdaNorm embeddings | `4` |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:50-57]()

### Head Configuration

The head component converts processed features back to audio.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `class_path` | The head class to use | `decoder.heads.ISTFTHead` |
| `dim` | Dimension of input from backbone | `768` |
| `n_fft` | FFT size for inverse STFT | Varies by frame rate |
| `hop_length` | Hop length for STFT | Varies by frame rate |
| `padding` | Padding type | `same` |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:59-65](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:59-65]()

## Frame Rate Configurations

WavTokenizer supports different frame rates (tokens per second), with specific parameter adjustments for each rate.

```mermaid
graph TD
    A["Frame Rate Configurations"] --> B["40 tokens/second"]
    A --> C["75 tokens/second"]
    
    B --> B1["downsamples: [6, 5, 5, 4]"]
    B --> B2["n_fft: 2400"]
    B --> B3["hop_length: 600"]
    
    C --> C1["downsamples: [8, 5, 4, 2]"]
    C --> C2["n_fft: 1280"]
    C --> C3["hop_length: 320"]
    
    B1 -.- D["Affects token rate"]
    C1 -.- D
    
    B2 -.- E["Affects audio quality"]
    B3 -.- E
    C2 -.- E
    C3 -.- E
```

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:46](), [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:63-64](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:46](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:63-64]()

### 40 Tokens/Second Configuration

For applications requiring 40 tokens per second:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `dowmsamples` | `[6, 5, 5, 4]` | Determines the token rate through downsampling |
| `n_fft` | `2400` | FFT size for ISTFT reconstruction |
| `hop_length` | `600` | Hop length for STFT, corresponds to 40 tokens/second at 24kHz |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:46](), [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:63-64]()

### 75 Tokens/Second Configuration

For applications requiring 75 tokens per second:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `dowmsamples` | `[8, 5, 4, 2]` | Determines the token rate through downsampling |
| `n_fft` | `1280` | FFT size for ISTFT reconstruction |
| `hop_length` | `320` | Hop length for STFT, corresponds to 75 tokens/second at 24kHz |

Sources: [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:46](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:63-64]()

## Trainer Configuration

The `trainer` section controls the training process using PyTorch Lightning.

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `logger.class_path` | Logger class | `pytorch_lightning.loggers.TensorBoardLogger` |
| `logger.init_args.save_dir` | Directory to save logs | Path to results directory |
| `max_steps` | Maximum number of training steps | `2000000` |
| `limit_val_batches` | Limit on validation batches | `100` or `200` |
| `accelerator` | Hardware accelerator type | `gpu` |
| `strategy` | Distributed training strategy | `ddp` |
| `devices` | GPU devices to use | `[0,1,2,3,4,5,6,7]` |
| `log_every_n_steps` | Frequency of logging | `1000` |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:67-94](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml:67-94]()

### Trainer Callbacks

WavTokenizer uses several PyTorch Lightning callbacks:

| Callback | Purpose |
|----------|---------|
| `LearningRateMonitor` | Monitors and logs learning rate changes |
| `ModelSummary` | Prints model summary at start of training |
| `ModelCheckpoint` | Saves model checkpoints based on validation loss |
| `GradNormCallback` | Custom callback for gradient norm monitoring |

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml:72-83]()

## Configuration Naming Convention

WavTokenizer configuration files follow a naming convention that encodes key parameters:

```
wavtokenizer_[data]_frame[tokens_per_second]_[duration]_nq[num_quantizers]_code[vq_bins]_dim[input_dim]_kmeans[clusters]_[architecture].yaml
```

For example, in `wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml`:
- `smalldata`: Data subset used
- `frame40`: 40 tokens per second
- `3s`: 3-second audio segments
- `nq1`: 1 quantizer
- `code4096`: 4096 VQ bins
- `dim512`: 512 input dimension
- `kmeans200`: 200 K-means clusters
- `attn`: Attention-based architecture

Sources: [configs/wavtokenizer_smalldata_frame40_3s_nq1_code4096_dim512_kmeans200_attn.yaml](), [configs/wavtokenizer_smalldata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/demo.txt](data/demo.txt)
- [decoder/__pycache__/dataset.cpython-310.pyc](decoder/__pycache__/dataset.cpython-310.pyc)

</details>



This document explains how audio data is processed, loaded, and managed within the WavTokenizer system. It covers the data configuration, dataset classes, audio processing pipeline, and how these components integrate with the training and inference workflows.

## Data Configuration System

Audio data handling in WavTokenizer is configured using the `DataConfig` dataclass, which centralizes all parameters related to data processing.

```mermaid
classDiagram
    class "DataConfig" {
        +str filelist_path
        +int sampling_rate
        +int num_samples
        +int batch_size
        +int num_workers
    }
```

Key configuration parameters include:
- `filelist_path`: Path to a text file containing audio file paths
- `sampling_rate`: Target sampling rate for audio processing (typically 24kHz)
- `num_samples`: Number of samples to include in each audio segment
- `batch_size`: Number of examples in each batch
- `num_workers`: Number of parallel workers for data loading

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:8-13]()

## Data Module Architecture

WavTokenizer implements a PyTorch Lightning-based data loading architecture with two main components:

```mermaid
classDiagram
    class "VocosDataModule" {
        -DataConfig train_config
        -DataConfig val_config
        +__init__(train_params, val_params)
        +_get_dataloader(cfg, train)
        +train_dataloader()
        +val_dataloader()
    }
    
    class "VocosDataset" {
        -list fileList
        -int sampling_rate
        -int num_samples
        -bool train
        +__init__(cfg, train)
        +__len__()
        +__getitem__(index)
    }
    
    class "LightningDataModule" {
        <<abstract>>
        +train_dataloader()
        +val_dataloader()
        +test_dataloader()
    }
    
    class "PyTorch_Dataset" {
        <<abstract>>
        +__len__()
        +__getitem__()
    }
    
    "VocosDataModule" --|> "LightningDataModule"
    "VocosDataset" --|> "PyTorch_Dataset"
    "VocosDataModule" ..> "VocosDataset" : creates
```

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:14-30](), [decoder/__pycache__/dataset.cpython-310.pyc:31-59]()

### VocosDataModule

The `VocosDataModule` class extends PyTorch Lightning's `LightningDataModule` and provides the interface between the training system and the dataset:

- Manages separate configurations for training and validation data
- Creates appropriate DataLoaders with the right parameters
- Implements `train_dataloader()` and `val_dataloader()` methods required by Lightning

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:14-30]()

### VocosDataset

The `VocosDataset` class handles individual audio file loading and processing:

- Reads the file list specified in the configuration
- Loads individual audio files when requested through `__getitem__`
- Processes audio by normalizing, resampling, and handling length issues
- Prepares individual audio examples for batching

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:31-59]()

## Audio Processing Pipeline

The audio processing pipeline in WavTokenizer transforms raw audio files into tensor inputs suitable for the model:

```mermaid
flowchart TD
    A["Audio File Path"] --> B["Load Audio\n(soundfile.read)"]
    B --> C["Convert to Tensor\n(torch.tensor)"]
    C --> D["Add Channel Dimension\n(unsqueeze)"]
    D --> E["Normalize\n(mean removal)"]
    
    E --> F{"Sample Rate\nCorrect?"}
    F -->|"No"| G["Resample\n(torchaudio.functional.resample)"]
    F -->|"Yes"| H["Skip Resampling"]
    
    G --> I{"Audio Length\nCheck"}
    H --> I
    
    I -->|"Too Short"| J["Pad\n(torch.cat with padding)"]
    I -->|"Too Long"| K{"Training Mode?"}
    
    K -->|"Yes"| L["Random Segment\n(random start point)"]
    K -->|"No"| M["First Segment\n(fixed start point)"]
    
    J --> N["Final Audio Tensor"]
    L --> N
    M --> N
```

Key processing operations include:

1. **Loading**: Audio files are loaded using the `soundfile` library
2. **Tensor Conversion**: Audio data is converted to PyTorch tensors
3. **Normalization**: Audio is normalized to control amplitude
4. **Resampling**: Audio is resampled to the target sampling rate if necessary
5. **Length Handling**:
   - Short audio: Padded to reach the required length
   - Long audio: Segmented (randomly selected during training, first segment during validation)

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:35-58]()

## File List Format

WavTokenizer uses a simple text file format to specify audio files for processing. Each line contains a path to an audio file:

```
./example1.wav
./example2.wav
./example3.mp3
./example4.flac
```

This format:
- Lists one audio file path per line
- Supports various audio formats (WAV, MP3, FLAC, etc.)
- Can use absolute or relative paths depending on your configuration

Sources: [data/demo.txt:1-4]()

## Data Flow in Training and Inference

The data handling components integrate with both training and inference processes:

```mermaid
sequenceDiagram
    participant "Config" as C
    participant "VocosDataModule" as DM
    participant "DataLoader" as DL
    participant "VocosDataset" as DS
    participant "WavTokenizer" as M
    
    C->>DM: Initialize with parameters
    
    Note over DM,DS: Training Phase
    DM->>DS: Create training dataset
    DM->>DL: Create DataLoader with dataset
    DL->>DS: Request batch items
    DS->>DS: Load & process audio files
    DS->>DL: Return processed items
    DL->>DM: Collate items into batch
    DM->>M: Provide batched data
    M->>M: Train on data
    
    Note over DM,DS: Validation Phase
    DM->>DS: Create validation dataset
    DM->>DL: Create DataLoader with dataset
    DL->>DS: Request batch items
    DS->>DS: Load & process audio files
    DS->>DL: Return processed items
    DL->>DM: Collate items into batch
    DM->>M: Provide batched data
    M->>M: Evaluate on data
```

During training, the data module creates both training and validation datasets, configures appropriate DataLoaders, and feeds batches to the model. The training dataset applies random segment selection to increase variety, while the validation dataset uses consistent segments for reproducible evaluation.

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:19-29]()

## Batch Processing

The batch processing logic converts individual audio samples into training-ready batches:

| Operation | Description | Responsible Component |
|-----------|-------------|------------------------|
| File loading | Reads audio files from disk | `VocosDataset.__getitem__` |
| Audio normalization | Centers audio around zero mean | `VocosDataset.__getitem__` |
| Length adjustment | Ensures consistent audio length | `VocosDataset.__getitem__` |
| Batching | Groups samples into batches | `DataLoader` |
| Device transfer | Moves data to GPU if available | `LightningDataModule` |

This pipeline ensures that audio data is properly loaded, processed, and batched for efficient model training and evaluation.

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:31-59]()

## Integration with Model Training

The data handling system interfaces with the training pipeline through the PyTorch Lightning framework:

```mermaid
flowchart LR
    A["Audio Files\n(filelist_path)"] --> B["VocosDataset"]
    B --> C["VocosDataModule"]
    C --> D["PyTorch Lightning\nTrainer"]
    D --> E["WavTokenizer\nModel"]
    
    subgraph "Data Processing"
        B
    end
    
    subgraph "Data Management"
        C
    end
    
    subgraph "Training Loop"
        D
    end
    
    subgraph "Model"
        E
    end
```

The PyTorch Lightning integration enables:
- Automatic handling of training and validation loops
- Efficient loading of data with multiple workers
- Proper device management (CPU/GPU transfers)
- Integration with checkpointing and logging systems

By following this architecture, WavTokenizer achieves efficient data handling while maintaining a clean separation between data processing logic and model training code.

Sources: [decoder/__pycache__/dataset.cpython-310.pyc:14-30]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [decoder/__init__.py](decoder/__init__.py)
- [decoder/__pycache__/__init__.cpython-310.pyc](decoder/__pycache__/__init__.cpython-310.pyc)
- [decoder/__pycache__/__init__.cpython-38.pyc](decoder/__pycache__/__init__.cpython-38.pyc)

</details>



This page provides comprehensive documentation for the WavTokenizer API, detailing all public classes, methods, and interfaces available for users. For system architecture overview, see [System Architecture](#2), and for usage examples, see [Usage Guide](#3).

## 1. WavTokenizer Class Overview

The `WavTokenizer` class is the primary interface for interacting with the WavTokenizer system, enabling audio encoding into discrete tokens and decoding tokens back to audio.

```mermaid
classDiagram
    class WavTokenizer {
        +from_pretrained0802(config_path, model_path) static
        +encode_infer(wav, bandwidth_id)
        +decode(features, bandwidth_id)
        +codes_to_features(audio_tokens)
    }
    
    class FeatureExtractor {
        +forward(audio)
    }
    
    class Backbone {
        +forward(features)
    }
    
    class Head {
        +forward(processed_features)
    }
    
    WavTokenizer --> FeatureExtractor : "uses"
    WavTokenizer --> Backbone : "uses"
    WavTokenizer --> Head : "uses"
```

Sources: [decoder/__init__.py](), [README.md:56-76]()

## 2. Core Methods

### 2.1 Loading a Model

```python
@staticmethod
def from_pretrained0802(config_path, model_path)
```

Loads a pretrained WavTokenizer model from disk.

**Parameters:**
- `config_path` (str): Path to the model configuration YAML file
- `model_path` (str): Path to the model checkpoint file (.ckpt)

**Returns:**
- An initialized `WavTokenizer` object

**Example:**
```python
wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
```

Sources: [README.md:66]()

### 2.2 Encoding Audio

```python
def encode_infer(wav, bandwidth_id)
```

Encodes raw audio into features and discrete tokens.

**Parameters:**
- `wav` (torch.Tensor): Audio waveform tensor of shape `[1, T]` where T is the number of samples
- `bandwidth_id` (torch.Tensor): Tensor specifying the bandwidth configuration (usually `torch.tensor([0])`)

**Returns:**
- `features` (torch.Tensor): Encoded audio features
- `discrete_code` (torch.Tensor): Discrete tokens representing the audio

**Example:**
```python
features, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=torch.tensor([0]))
```

Sources: [README.md:74]()

### 2.3 Decoding to Audio

```python
def decode(features, bandwidth_id)
```

Converts encoded features back to audio waveform.

**Parameters:**
- `features` (torch.Tensor): Encoded audio features from encoder or converted from tokens
- `bandwidth_id` (torch.Tensor): Tensor specifying the bandwidth configuration (usually `torch.tensor([0])`)

**Returns:**
- `audio_out` (torch.Tensor): Reconstructed audio waveform

**Example:**
```python
audio_out = wavtokenizer.decode(features, bandwidth_id=torch.tensor([0]))
```

Sources: [README.md:75]()

### 2.4 Converting Tokens to Features

```python
def codes_to_features(audio_tokens)
```

Converts discrete tokens back to features that can be decoded.

**Parameters:**
- `audio_tokens` (torch.Tensor): Discrete tokens of shape `[n_q, 1, t]` or `[n_q, t]` where:
  - `n_q` is the number of quantizers
  - `t` is the sequence length

**Returns:**
- `features` (torch.Tensor): Feature representation that can be passed to the `decode` method

**Example:**
```python
features = wavtokenizer.codes_to_features(audio_tokens)
```

Sources: [README.md:109]()

## 3. Data Formats and Requirements

### 3.1 Audio Input Format

- **Sample rate**: 24kHz (if different, use `convert_audio` helper function)
- **Channels**: Mono (single channel)
- **Type**: torch.Tensor with shape `[1, T]` where T is the number of samples
- **Device**: Same device as the model (CPU or CUDA)

### 3.2 Discrete Code Output Format

- **Shape**: `[n_q, t]` or `[n_q, 1, t]`
- **Type**: Integer tensor (torch.LongTensor)
- **Components**:
  - `n_q`: Number of quantizers
  - `t`: Sequence length (proportional to audio length)
  - For 40 tokens/s rate: t = audio_length_in_seconds * 40
  - For 75 tokens/s rate: t = audio_length_in_seconds * 75

### 3.3 Feature Format

Internal representation used between encoding and decoding stages.

```mermaid
flowchart LR
    A["Raw Audio"] -->|"encode_infer()"| B["Features"]
    A -->|"encode_infer()"| C["Discrete Codes"]
    C -->|"codes_to_features()"| B
    B -->|"decode()"| D["Reconstructed Audio"]
```

Sources: [README.md:52-112]()

## 4. Model Variants

WavTokenizer offers various model configurations optimized for different use cases:

| Model Name | Token Rate | Domain | Configuration Parameter |
|------------|------------|--------|-------------------------|
| WavTokenizer-small-600-24k-4096 | 40 tokens/s | Speech | `config_path` points to specific config |
| WavTokenizer-small-320-24k-4096 | 75 tokens/s | Speech | `config_path` points to specific config |
| WavTokenizer-medium-320-24k-4096 | 75 tokens/s | Speech, Audio, Music | `config_path` points to specific config |
| WavTokenizer-large-600-24k-4096 | 40 tokens/s | Speech, Audio, Music | `config_path` points to specific config |
| WavTokenizer-large-320-24k-4096 | 75 tokens/s | Speech, Audio, Music | `config_path` points to specific config |

Sources: [README.md:114-123]()

## 5. Complete API Usage Flow

The following diagram illustrates the complete API usage flow for the three main use cases of WavTokenizer:

```mermaid
flowchart TD
    subgraph "Model Loading"
        A1["config_path"] --> A2["from_pretrained0802()"]
        A3["model_path"] --> A2
        A2 --> A4["wavtokenizer instance"]
    end
    
    subgraph "Use Case 1: Audio Reconstruction"
        B1["Raw Audio"] --> B2["encode_infer()"]
        B2 --> B3["features"]
        B3 --> B4["decode()"]
        B4 --> B5["Reconstructed Audio"]
    end
    
    subgraph "Use Case 2: Generate Discrete Codes"
        C1["Raw Audio"] --> C2["encode_infer()"]
        C2 --> C3["discrete_code"]
    end
    
    subgraph "Use Case 3: Reconstruct from Codes"
        D1["audio_tokens"] --> D2["codes_to_features()"]
        D2 --> D3["features"]
        D3 --> D4["decode()"]
        D4 --> D5["Reconstructed Audio"]
    end
    
    A4 --> B2
    A4 --> C2
    A4 --> D2
    A4 --> D4
```

Sources: [README.md:48-112]()

## 6. Utility Functions

### 6.1 Audio Conversion

```python
from encoder.utils import convert_audio

wav = convert_audio(wav, original_sr, target_sr=24000, target_channels=1)
```

**Parameters:**
- `wav` (torch.Tensor): Input audio
- `original_sr` (int): Original sample rate
- `target_sr` (int): Target sample rate (default: 24000)
- `target_channels` (int): Target number of channels (default: 1)

**Returns:**
- `wav` (torch.Tensor): Converted audio tensor

Sources: [README.md:71]()

## 7. Error Handling

Common errors and their solutions:

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| Shape mismatch | Incorrect audio format | Ensure audio is mono, 24kHz, and correct tensor shape |
| Device mismatch | Model and data on different devices | Move both to same device (CPU or GPU) |
| Bandwidth ID error | Incorrect bandwidth_id value | Use torch.tensor([0]) as default |
| Out of memory | Audio too long | Process in smaller segments |

## 8. Bandwidth ID

The `bandwidth_id` parameter configures the quality level during encoding and decoding. Default is `torch.tensor([0])` for highest quality.

```python
bandwidth_id = torch.tensor([0])  # Default/highest quality
```

Sources: [README.md:72]()

## 9. Multi-Domain Support

The WavTokenizer API is designed to work across multiple audio domains:

```mermaid
flowchart LR
    A["WavTokenizer API"] --> B["Speech Domain"]
    A --> C["Music Domain"]
    A --> D["General Audio Domain"]
    
    subgraph "Model Selection"
        E["Small Models"] --> B
        F["Medium Models"] --> B & C & D
        G["Large Models"] --> B & C & D
    end
```

Sources: [README.md:114-123]()