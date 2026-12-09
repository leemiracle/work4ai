<!-- source: DeepWiki mcp.deepwiki.com · repo gemelo-ai/vocos · page 2 Core Architecture · fetched 2026-12-09 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/__init__.py](vocos/__init__.py)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This document explains the fundamental architecture of Vocos, a neural vocoder that synthesizes audio waveforms from acoustic features using a Fourier-based approach. It covers the core components, data flow, and implementation details of the system. For specific details about individual components, see the child pages on [Feature Extractors](#2.1), [Backbone Models](#2.2), [Fourier Heads](#2.3), and [Discriminators](#2.4).

## System Overview

Vocos is designed around a modular architecture that transforms acoustic features (either mel-spectrograms or EnCodec tokens) into high-quality audio waveforms. Unlike traditional time-domain vocoders, Vocos generates spectral coefficients that are converted to audio using inverse Fourier transforms, enabling fast and high-quality synthesis in a single forward pass.

```mermaid
graph TD
    Input["Input Features"] --> Vocos["Vocos"]
    Vocos --> Output["Audio Output"]
    
    subgraph "Core Components"
        Vocos --> FE["Feature Extractor"]
        Vocos --> BB["Backbone"]
        Vocos --> HD["Fourier Head"]
        
        FE --> BB
        BB --> HD
    end
```

The fundamental architecture consists of three main components that work together to perform the audio synthesis:

1. **Feature Extractor**: Processes and prepares input acoustic features (mel-spectrograms or EnCodec tokens)
2. **Backbone**: Neural network that transforms the features 
3. **Fourier Head**: Generates spectral coefficients and reconstructs audio through inverse Fourier transform

Sources: [vocos/pretrained.py:33-47](), [README.md:6-9]()

## Core Components and Inheritance Structure

The Vocos architecture follows a clear inheritance structure that enables modularity and flexibility:

```mermaid
classDiagram
    class Vocos {
        +feature_extractor: FeatureExtractor
        +backbone: Backbone
        +head: FourierHead
        +forward(audio_input)
        +decode(features_input)
        +codes_to_features(codes)
    }
    
    class FeatureExtractor {
        <<interface>>
        +forward()
    }
    
    class Backbone {
        <<interface>>
        +forward()
    }
    
    class FourierHead {
        <<interface>>
        +forward()
    }
    
    Vocos --> FeatureExtractor : contains
    Vocos --> Backbone : contains
    Vocos --> FourierHead : contains
    
    FeatureExtractor <|-- MelSpectrogramFeatures
    FeatureExtractor <|-- EncodecFeatures
    
    Backbone <|-- VocosBackbone
    Backbone <|-- VocosResNetBackbone
    
    FourierHead <|-- ISTFTHead
    FourierHead <|-- IMDCTSymExpHead
    FourierHead <|-- IMDCTCosHead
```

Each component can be replaced with different implementations:

- **Feature Extractors**: Two implementations for different input formats:
  - `MelSpectrogramFeatures`: Processes mel-spectrograms
  - `EncodecFeatures`: Processes EnCodec tokens with bandwidth conditioning

- **Backbone Models**: Two neural network architectures:
  - `VocosBackbone`: Based on ConvNeXt blocks
  - `VocosResNetBackbone`: Based on ResNet blocks

- **Fourier Heads**: Three implementations for audio reconstruction:
  - `ISTFTHead`: Uses Inverse Short-Time Fourier Transform
  - `IMDCTSymExpHead`: Uses IMDCT with symmetric extension parameterization
  - `IMDCTCosHead`: Uses IMDCT with cosine parameterization

Sources: [vocos/pretrained.py:33-47]()

## Data Flow

The data flow through the Vocos system follows a sequential process:

```mermaid
flowchart LR
    Input["Input Features"] --> FE["Feature Extractor"]
    FE --> BB["Backbone"]
    BB --> HD["Fourier Head"]
    HD --> SC["Spectral Coefficients"]
    SC --> IFT["Inverse Fourier Transform"]
    IFT --> Audio["Audio Waveform"]
```

1. **Input Processing**: The feature extractor processes the input acoustic features (mel-spectrograms or EnCodec tokens)
2. **Feature Transformation**: The backbone network applies a series of transformations to these features
3. **Spectral Coefficient Generation**: The Fourier head generates spectral coefficients
4. **Audio Synthesis**: These coefficients are converted to audio using inverse Fourier transforms

The system differentiates between two primary processing pathways:

```mermaid
flowchart TD
    subgraph "Mel-Spectrogram Pathway"
        MelInput["Mel-Spectrogram"] --> MelFE["MelSpectrogramFeatures"]
        MelFE --> MelBB["VocosBackbone"]
        MelBB --> MelHD["ISTFTHead"]
        MelHD --> MelAudio["Audio Output"]
    end
    
    subgraph "EnCodec Pathway"
        ECInput["EnCodec Tokens"] --> ECFE["EncodecFeatures"]
        BW["Bandwidth ID"] --> ECBB["VocosBackbone"]
        ECFE --> ECBB
        ECBB --> ECHD["ISTFTHead"]
        ECHD --> ECOut["Audio Output"]
    end
```

- **Mel-Spectrogram Pathway**: Directly processes mel-spectrograms through the backbone and head
- **EnCodec Pathway**: Processes EnCodec tokens with additional bandwidth conditioning, enabling quality-bandwidth tradeoffs

Sources: [vocos/pretrained.py:82-97](), [vocos/pretrained.py:99-114](), [notebooks/Bark+Vocos.ipynb:134-159]()

## Implementation Details

The main `Vocos` class is implemented as a PyTorch module that orchestrates the three core components:

```python
class Vocos(nn.Module):
    def __init__(
        self, feature_extractor: FeatureExtractor, backbone: Backbone, head: FourierHead,
    ):
        super().__init__()
        self.feature_extractor = feature_extractor
        self.backbone = backbone
        self.head = head
```

The class provides three main methods for interacting with the model:

1. **`forward`**: Performs copy-synthesis from audio waveform
2. **`decode`**: Decodes audio from features (mel-spectrograms or EnCodec features)
3. **`codes_to_features`**: Converts EnCodec tokens to features using codebook weights

### Model Loading and Configuration

Vocos supports loading pretrained models using the `from_pretrained` method:

```mermaid
flowchart LR
    FromPretrained["from_pretrained()"] --> DownloadConfig["Download config.yaml"]
    DownloadConfig --> DownloadModel["Download pytorch_model.bin"]
    DownloadModel --> LoadHparams["Load hyperparameters"]
    LoadHparams --> InstantiateComponents["Instantiate components"]
    InstantiateComponents --> LoadWeights["Load model weights"]
    LoadWeights --> ModelReady["Return initialized model"]
```

The model initialization process:
1. Downloads configuration and model weights from Hugging Face
2. Instantiates components based on the configuration
3. Loads the weights into the model
4. Returns the initialized model ready for inference

Sources: [vocos/pretrained.py:49-79]()

### Component Integration

The components are integrated through clear interfaces that ensure modularity:

| Component | Interface Method | Purpose |
|-----------|------------------|---------|
| Feature Extractor | `forward(audio_input, **kwargs)` | Extracts features from input |
| Backbone | `forward(features_input, **kwargs)` | Transforms features |
| Head | `forward(processed_features)` | Generates spectral coefficients and audio |

The model's modular design allows for easy customization, with different implementations available for each component to handle various use cases. The architecture is optimized for fast, high-quality audio synthesis while maintaining flexibility for different input types and quality requirements.

Sources: [vocos/pretrained.py:33-47](), [vocos/pretrained.py:82-97](), [vocos/pretrained.py:99-114]()

## Inference Pipeline

During inference, Vocos follows these steps:

```mermaid
flowchart TD
    Start["Input: Features or Audio"] --> CheckInput["Check input type"]
    
    CheckInput -->|"Audio Input"| Forward["forward() method"]
    Forward --> ExtractFeatures["Extract features with feature_extractor"]
    ExtractFeatures --> DecodeFeatures["Decode features to audio"]
    
    CheckInput -->|"Feature Input"| Decode["decode() method"]
    Decode --> ProcessBackbone["Process through backbone"]
    ProcessBackbone --> GenerateAudio["Generate audio with head"]
    
    CheckInput -->|"EnCodec Tokens"| CodesToFeatures["codes_to_features() method"]
    CodesToFeatures --> ConvertToFeatures["Convert tokens to features"]
    ConvertToFeatures --> Decode
    
    GenerateAudio --> Output["Output: Audio Waveform"]
    DecodeFeatures --> Output
```

The pipeline offers multiple entry points to accommodate different use cases:
- **Copy-synthesis**: Processing audio through the entire pipeline
- **Feature decoding**: Directly generating audio from mel-spectrograms or EnCodec features
- **Token conversion**: Converting EnCodec tokens to features before decoding

Sources: [vocos/pretrained.py:82-97](), [vocos/pretrained.py:99-114](), [vocos/pretrained.py:116-143](), [notebooks/Bark+Vocos.ipynb:228-234]()

---

