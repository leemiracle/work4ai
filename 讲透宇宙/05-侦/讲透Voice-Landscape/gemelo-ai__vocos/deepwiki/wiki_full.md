# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vocos/__init__.py](vocos/__init__.py)

</details>



This page provides a high-level introduction to Vocos, a neural vocoder designed for high-quality audio synthesis. Vocos transforms acoustic features (such as mel-spectrograms or EnCodec tokens) into realistic audio waveforms using a unique Fourier-based approach.

For detailed information about specific components, refer to [Core Architecture](#2) and its subpages.

## What is Vocos?

Vocos is a neural vocoder that synthesizes audio waveforms from acoustic features using a Generative Adversarial Network (GAN) architecture. Unlike traditional GAN-based vocoders that model audio directly in the time domain, Vocos generates spectral coefficients which are then converted to audio through inverse Fourier transforms, resulting in faster audio reconstruction.

```mermaid
flowchart LR
    subgraph "Vocos Neural Vocoder"
        direction LR
        input["Input Features<br>(Mel-spectrogram/EnCodec tokens)"] --> vocosModel["Vocos Model"]
        vocosModel --> spectral["Spectral Coefficients"]
        spectral --> ift["Inverse Fourier Transform"]
        ift --> audio["Audio Waveform"]
    end
    
    style input fill:#f9f9f9
    style audio fill:#f9f9f9
```

Sources: [README.md:6-9]()

## Key Features and Capabilities

- **Fast inference**: Generates high-quality audio in a single forward pass
- **Flexible input options**: Works with both mel-spectrograms and EnCodec tokens
- **Multiple reconstruction methods**: Offers various inverse transform heads (ISTFT, IMDCT)
- **Bandwidth control**: Supports quality-bandwidth tradeoffs when using EnCodec tokens
- **Integration potential**: Can be combined with other audio models like Bark

Sources: [README.md:6-9](), [README.md:27-77]()

## System Architecture

Vocos consists of three main components that work together to transform acoustic features into audio:

```mermaid
graph TD
    subgraph "Vocos System Architecture"
        input["Input Features"] --> extractor["Feature Extractor"]
        extractor --> backbone["Backbone Network"]
        backbone --> head["Fourier Head"]
        head --> audio["Audio Output"]
    end

    subgraph "Feature Extractors"
        MelSpectrogramFeatures["MelSpectrogramFeatures"]
        EncodecFeatures["EncodecFeatures"]
    end

    subgraph "Backbone Networks"
        VocosBackbone["VocosBackbone<br>(ConvNeXt blocks)"]
        VocosResNetBackbone["VocosResNetBackbone<br>(ResNet blocks)"]
    end

    subgraph "Fourier Heads"
        ISTFTHead["ISTFTHead"]
        IMDCTSymExpHead["IMDCTSymExpHead"]
        IMDCTCosHead["IMDCTCosHead"]
    end

    extractor -.- MelSpectrogramFeatures
    extractor -.- EncodecFeatures
    backbone -.- VocosBackbone
    backbone -.- VocosResNetBackbone
    head -.- ISTFTHead
    head -.- IMDCTSymExpHead
    head -.- IMDCTCosHead

    style input fill:#f9f9f9
    style audio fill:#f9f9f9
```

Sources: [vocos/__init__.py:1-2]()

1. **Feature Extractor**: Processes input features (mel-spectrograms or EnCodec tokens) to prepare them for the backbone
2. **Backbone Network**: Applies a series of convolutional blocks to transform features into a latent representation
3. **Fourier Head**: Generates spectral coefficients and applies an inverse transform to produce audio waveforms

More details about each component can be found in the [Feature Extractors](#2.1), [Backbone Models](#2.2), and [Fourier Heads](#2.3) pages.

## Processing Pathways

Vocos supports two main processing pathways depending on the input type:

```mermaid
flowchart TD
    subgraph "Mel-Spectrogram Pathway"
        melInput["Mel-Spectrogram Input"] --> melFeat["MelSpectrogramFeatures"]
        melFeat --> melBackbone["VocosBackbone"]
        melBackbone --> melHead["ISTFTHead"]
        melHead --> melAudio["Audio Output"]
    end
    
    subgraph "EnCodec Pathway"
        encInput["EnCodec Tokens Input"] --> bwID["Bandwidth ID"]
        bwID --> encFeat["EncodecFeatures"]
        encFeat --> encBackbone["VocosBackbone<br>(with AdaLayerNorm)"]
        encBackbone --> encHead["ISTFTHead"]
        encHead --> encAudio["Audio Output"]
    end
    
    style melInput fill:#f9f9f9
    style encInput fill:#f9f9f9
    style melAudio fill:#f9f9f9
    style encAudio fill:#f9f9f9
```

Sources: [README.md:27-77]()

### Mel-Spectrogram to Audio

This pathway transforms mel-spectrograms directly into audio waveforms, providing a straightforward process for audio synthesis.

### EnCodec to Audio

This pathway processes EnCodec tokens and a bandwidth parameter to generate audio with control over the quality-bandwidth tradeoff.

## Pre-trained Models

Vocos provides pre-trained models accessible through the Hugging Face Hub:

| Model | Input Type | Dataset | Parameters |
|-------|------------|---------|------------|
| `charactr/vocos-mel-24khz` | Mel-spectrogram | LibriTTS | 13.5M |
| `charactr/vocos-encodec-24khz` | EnCodec tokens | DNS Challenge | 7.9M |

Sources: [README.md:83-88]()

## Usage Examples

### Basic Example with Mel-Spectrogram

```python
from vocos import Vocos

vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")
audio = vocos.decode(mel_spectrogram)
```

### EnCodec Tokens Example

```python
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")
features = vocos.codes_to_features(audio_tokens)
audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

For more detailed usage instructions and examples, see [Using Pre-trained Models](#3).

Sources: [README.md:27-77]()

## Integration Capabilities

Vocos can be integrated with other audio models for end-to-end audio generation pipelines. A notable example is integration with the Bark text-to-audio model, as shown in the provided notebook.

```mermaid
flowchart LR
    text["Text Input"] --> bark["Bark Model"]
    bark --> tokens["EnCodec Tokens"]
    tokens --> vocos["Vocos Vocoder"]
    vocos --> audio["Audio Output"]
    
    style text fill:#f9f9f9
    style audio fill:#f9f9f9
```

Sources: [README.md:79-81]()

## Training Pipeline

Vocos employs a GAN-based training approach, using discriminators to improve audio quality through adversarial training:

```mermaid
graph TD
    subgraph "GAN Training Process"
        input["Input Features"] --> generator["Generator<br>(Vocos Model)"]
        generator --> genAudio["Generated Audio"]
        realAudio["Real Audio"] --> discriminator["Discriminators<br>(MPD & MRD)"]
        genAudio --> discriminator
        discriminator --> losses["Losses<br>(Mel, Adversarial, Feature Matching)"]
        losses --> update["Model Update"]
        update --> generator
    end
    
    style input fill:#f9f9f9
    style realAudio fill:#f9f9f9
```

For detailed information about training Vocos models, see the [Training Pipeline](#4) page.

Sources: [README.md:90-106]()

## Technical Insights

Vocos's design provides several advantages over traditional neural vocoders:

1. **Efficient audio generation**: By operating in the spectral domain rather than time domain, Vocos achieves faster audio synthesis
2. **High audio quality**: The GAN-based training approach with specialized discriminators helps produce realistic audio
3. **Flexible architecture**: Modular design allows for different feature extractors, backbones, and reconstruction methods
4. **Controllable generation**: When using EnCodec tokens, bandwidth can be controlled to balance quality and efficiency

For more advanced topics and customization options, see [Advanced Topics](#5).

---

# Page: Core Architecture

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

# Page: Feature Extractors

# Feature Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/feature_extractors.py](vocos/feature_extractors.py)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



## Purpose and Scope

Feature extractors in Vocos are responsible for converting input audio or encoded tokens into a format suitable for the backbone network. This document details the different feature extraction methods available in Vocos and their implementations. The two primary feature extractors are:

1. **MelSpectrogramFeatures** - Converts audio waveforms to mel-spectrogram representations
2. **EncodecFeatures** - Processes audio using EnCodec or directly handles EnCodec tokens 

For information about how these features are processed by backbone models, see [Backbone Models](#2.2).

```mermaid
graph TD
    subgraph "Feature Extractors in Vocos Architecture"
        Audio["Audio Waveform<br>(Input)"] --> |"Extract Features"| FeatureExt["FeatureExtractor"]
        EncodecTokens["EnCodec Tokens<br>(Alternative Input)"] --> |"codes_to_features"| FeatureExt
        
        FeatureExt --> |"Features"| Backbone["Backbone Network"]
        Backbone --> Head["Fourier Head"]
        Head --> AudioOut["Audio Waveform<br>(Output)"]
    end
    
    classDef main fill:#ddd,stroke:#333,stroke-width:1px;
    class FeatureExt main;
```

Sources: [vocos/pretrained.py:33-144](), [vocos/feature_extractors.py:11-99]()

## Base FeatureExtractor Class

Vocos implements a base `FeatureExtractor` class that defines the common interface for all feature extractors. This abstract base class requires all implementers to define a `forward` method that processes audio and returns features.

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +forward(audio: Tensor, **kwargs) -> Tensor
    }
    
    FeatureExtractor <|-- MelSpectrogramFeatures
    FeatureExtractor <|-- EncodecFeatures
    
    class MelSpectrogramFeatures {
        -mel_spec: MelSpectrogram
        -padding: str
        +__init__(sample_rate, n_fft, hop_length, n_mels, padding)
        +forward(audio, **kwargs) -> Tensor
    }
    
    class EncodecFeatures {
        -encodec: EncodecModel
        -codebook_weights: Parameter
        -bandwidths: List[float]
        -num_q: int
        +__init__(encodec_model, bandwidths, train_codebooks)
        +get_encodec_codes(audio) -> Tensor
        +forward(audio, **kwargs) -> Tensor
    }
```

Sources: [vocos/feature_extractors.py:11-25]()

The base interface is simple but powerful:

```python
def forward(self, audio: torch.Tensor, **kwargs) -> torch.Tensor:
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

This design allows the main `Vocos` class to interact with any feature extractor in a consistent way, regardless of the underlying implementation.

Sources: [vocos/feature_extractors.py:14-25]()

## MelSpectrogramFeatures

The `MelSpectrogramFeatures` class extracts mel-spectrogram features from audio waveforms. Mel-spectrograms are a time-frequency representation of audio that approximates human auditory perception.

### Implementation Details

```mermaid
flowchart LR
    Audio["Audio Waveform"] --> |"Input"| Pad["Optional Padding"]
    Pad --> Mel["Mel-Spectrogram<br>Computation"]
    Mel --> Log["Safe Log<br>Transformation"]
    Log --> Features["Mel Features"]
```

Sources: [vocos/feature_extractors.py:28-49]()

The constructor takes several parameters:
- `sample_rate` (default: 24000 Hz) - The audio sample rate
- `n_fft` (default: 1024) - FFT window size
- `hop_length` (default: 256) - Hop length between frames 
- `n_mels` (default: 100) - Number of mel filterbanks
- `padding` (default: "center") - Padding mode ("center" or "same")

The `forward` method:
1. Applies padding if `padding` is set to "same"
2. Computes the mel-spectrogram using torchaudio's transform
3. Applies a safe logarithm to the mel-spectrogram 
4. Returns the features with shape (B, C, L)

The padding ensures that the output sequence length aligns correctly with the input audio length for later reconstruction.

Sources: [vocos/feature_extractors.py:29-49]()

## EncodecFeatures

The `EncodecFeatures` class leverages the EnCodec neural audio codec to extract features from audio. Unlike the mel-spectrogram approach, this feature extractor can both:
1. Convert raw audio to EnCodec embeddings
2. Convert EnCodec discrete tokens to continuous features suitable for the backbone

### Implementation Details

```mermaid
flowchart TB
    subgraph "EncodecFeatures"
        AudioIn["Audio Input"] --> Encoder["EnCodec Encoder"]
        Encoder --> Quantizer["EnCodec Quantizer"]
        Quantizer --> Codes["Discrete Codes"]
        
        TokenIn["Token Input<br>(via codes_to_features)"] --> Embedding["Embedding Lookup"]
        Codes --> Embedding
        
        Embedding --> Features["Continuous Features"]
    end
    
    subgraph "Bandwidth Control"
        BandwidthID["Bandwidth ID"] --> |"Sets"| TargetBandwidth["Target Bandwidth"]
        TargetBandwidth --> |"Controls"| Quantizer
    end
```

Sources: [vocos/feature_extractors.py:52-99](), [vocos/pretrained.py:116-143]()

The constructor takes:
- `encodec_model` (default: "encodec_24khz") - Which EnCodec model to use (24kHz or 48kHz)
- `bandwidths` (default: [1.5, 3.0, 6.0, 12.0]) - Available target bandwidths in kbps
- `train_codebooks` (default: False) - Whether to fine-tune the codebook weights

Key components:
1. **EnCodec model**: A pre-trained neural audio codec that encodes audio to discrete tokens
2. **Codebook weights**: The EnCodec quantizer weights used for embedding lookup
3. **Bandwidth control**: Determines how many codebooks are used, affecting quality and bitrate

The `forward` method requires a `bandwidth_id` parameter that selects which bandwidth to use from the `bandwidths` list. This allows dynamic quality control at inference time.

Sources: [vocos/feature_extractors.py:52-99](), [vocos/pretrained.py:116-143]()

### Special Functionality: codes_to_features

A unique capability of `EncodecFeatures` is the ability to directly convert EnCodec tokens to continuous features via the `codes_to_features` method in the `Vocos` class:

```python
@torch.inference_mode()
def codes_to_features(self, codes: torch.Tensor) -> torch.Tensor:
    """
    Transforms discrete tokens (codes) into feature embeddings using codebook weights.
    """
    # Implementation details...
    return features
```

This enables integration with token-generating models like Bark (text-to-audio) where tokens are generated directly without going through the audio domain first.

Sources: [vocos/pretrained.py:116-143](), [notebooks/Bark+Vocos.ipynb:105-143]()

## Feature Extraction Data Flow

```mermaid
flowchart LR
    subgraph "Input Sources"
        Audio["Audio Waveform"]
        Tokens["EnCodec Tokens"]
    end
    
    subgraph "Feature Extraction"
        Audio --> |"feature_extractor.forward()"| Features["Continuous Features<br>(B, C, L)"]
        Tokens --> |"vocos.codes_to_features()"| Features
    end
    
    subgraph "Processing Pipeline"
        Features --> |"backbone.forward()"| BackboneOut["Backbone Output"]
        BackboneOut --> |"head.forward()"| Audio2["Audio Output"]
    end
```

Sources: [vocos/pretrained.py:81-97](), [vocos/pretrained.py:116-143](), [notebooks/Bark+Vocos.ipynb:227-234]()

## Usage Examples

### Audio Copy-Synthesis with MelSpectrogramFeatures

When using the mel-spectrogram vocoder, the feature extraction process is straightforward:

1. Audio input is provided to the `Vocos.forward` method
2. The `MelSpectrogramFeatures` extractor computes the mel-spectrogram
3. The backbone and head process these features to reconstruct the audio

```python
# Audio copy-synthesis with mel-spectrogram vocoder
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")
audio_output = vocos(audio_input)  # Uses MelSpectrogramFeatures internally
```

Sources: [vocos/pretrained.py:81-97]()

### Token-to-Audio with EncodecFeatures

When working with EnCodec tokens (e.g., from Bark), the workflow is:

1. Generate EnCodec tokens using Bark or another model
2. Convert tokens to features using `vocos.codes_to_features`
3. Decode features to audio using `vocos.decode` with a bandwidth ID

```python
# Convert EnCodec tokens to audio (as shown in Bark+Vocos notebook)
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz") 
features = vocos.codes_to_features(audio_tokens_torch)
vocos_output = vocos.decode(features, bandwidth_id=torch.tensor([2], device=device))  # 6 kbps
```

Sources: [notebooks/Bark+Vocos.ipynb:227-234]()

## Technical Considerations

1. **Performance**: `MelSpectrogramFeatures` is generally faster but may result in lower audio quality compared to `EncodecFeatures`.

2. **Quality vs. Bitrate**: `EncodecFeatures` allows dynamic quality control through the `bandwidth_id` parameter, enabling tradeoffs between quality and computational requirements.

3. **Integration Capabilities**: `EncodecFeatures` with the `codes_to_features` method enables integration with token-based generative models like Bark.

Sources: [vocos/feature_extractors.py:11-99](), [notebooks/Bark+Vocos.ipynb:134-158]()

---

# Page: Backbone Models

# Backbone Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vocos/models.py](vocos/models.py)
- [vocos/modules.py](vocos/modules.py)

</details>



## Purpose and Overview

Backbone models in Vocos are responsible for processing extracted features and transforming them into a representation suitable for audio reconstruction. They serve as the core neural network architecture that preserves temporal resolution while extracting rich feature representations from input spectral features. This page covers the backbone implementations available in Vocos, their architecture details, and how they function within the larger system.

For information about the feature extraction process that precedes the backbone, see [Feature Extractors](#2.1). For details on the reconstruction heads that follow the backbone, see [Fourier Heads](#2.3).

Sources: [vocos/models.py:10-13]()

## Base Backbone Class

The `Backbone` abstract base class defines the interface that all backbone implementations must follow:

```mermaid
classDiagram
    class Backbone {
        <<abstract>>
        +forward(x: torch.Tensor, **kwargs) torch.Tensor
    }
    class nn.Module {
        +parameters()
        +to(device)
        +train()
        +eval()
    }
    nn.Module <|-- Backbone
```

The `Backbone` class inherits from PyTorch's `nn.Module` and defines an abstract `forward()` method that subclasses must implement. This method processes input tensors of shape `(B, C, L)` (batch size, channels, sequence length) and returns output tensors of shape `(B, L, H)` (batch size, sequence length, hidden dimension).

Sources: [vocos/models.py:10-23]()

## Backbone Implementations

Vocos provides two backbone implementations with different architectural characteristics:

```mermaid
classDiagram
    class Backbone {
        <<abstract>>
        +forward(x: torch.Tensor, **kwargs) torch.Tensor
    }
    
    class VocosBackbone {
        -input_channels: int
        -dim: int
        -intermediate_dim: int
        -num_layers: int
        -adanorm: bool
        -embed: nn.Conv1d
        -norm: nn.LayerNorm|AdaLayerNorm
        -convnext: nn.ModuleList
        -final_layer_norm: nn.LayerNorm
        +__init__(input_channels, dim, intermediate_dim, num_layers, layer_scale_init_value, adanorm_num_embeddings)
        +forward(x: torch.Tensor, **kwargs) torch.Tensor
        -_init_weights(m)
    }
    
    class VocosResNetBackbone {
        -input_channels: int
        -dim: int
        -num_blocks: int
        -embed: nn.Conv1d
        -resnet: nn.Sequential
        +__init__(input_channels, dim, num_blocks, layer_scale_init_value)
        +forward(x: torch.Tensor, **kwargs) torch.Tensor
    }
    
    Backbone <|-- VocosBackbone
    Backbone <|-- VocosResNetBackbone
```

Sources: [vocos/models.py:26-118]()

### VocosBackbone

The `VocosBackbone` class implements a backbone based on ConvNeXt blocks, which are adapted from the ConvNeXt architecture for 1D audio processing. It optionally supports conditional generation with Adaptive Layer Normalization.

#### Architecture

```mermaid
flowchart TB
    subgraph "VocosBackbone"
        Input["Input Features\n(B, C, L)"] --> Embed["Embedding Conv1d\n(kernel_size=7)"]
        Embed --> Norm["LayerNorm/AdaLayerNorm"]
        Norm --> ConvNeXtBlocks["ConvNeXt Blocks\n(num_layers)"]
        ConvNeXtBlocks --> FinalNorm["Final LayerNorm"]
        FinalNorm --> Output["Output Features\n(B, L, H)"]
    end
    
    subgraph "ConvNeXtBlock"
        CNInput["Block Input"] --> DWConv["Depthwise Conv\n(kernel_size=7)"]
        DWConv --> CNNorm["LayerNorm/AdaLayerNorm"]
        CNNorm --> PWConv1["Pointwise Conv 1\n(Linear)"]
        PWConv1 --> GELU["GELU Activation"]
        GELU --> PWConv2["Pointwise Conv 2\n(Linear)"]
        PWConv2 --> Gamma["Layer Scale Gamma\n(optional)"]
        CNInput --> ResAdd["Residual Addition"]
        Gamma --> ResAdd
        ResAdd --> CNOutput["Block Output"]
    end
    
    ConvNeXtBlocks -.-> CNInput
    CNOutput -.-> ConvNeXtBlocks
```

Key components:

1. **Embedding Layer**: A 1D convolutional layer that transforms input channels to the model dimension
2. **Normalization**: Either standard LayerNorm or conditional AdaLayerNorm
3. **ConvNeXt Blocks**: A stack of `num_layers` ConvNeXtBlock modules
4. **Final Layer Norm**: Normalizes the output features

Sources: [vocos/models.py:26-89](), [vocos/modules.py:8-60]()

#### Conditional Generation Support

The `VocosBackbone` can be configured for conditional generation by providing `adanorm_num_embeddings`, which enables:

1. **Conditional Normalization**: Uses `AdaLayerNorm` instead of standard `LayerNorm`
2. **Bandwidth ID Conditioning**: Models can be conditioned on different bandwidth settings
3. **Per-layer Adaptation**: Each ConvNeXtBlock can adjust its processing based on the condition

This is particularly useful for the EnCodec pathway, which requires different processing based on bandwidth settings.

Sources: [vocos/models.py:40-48](), [vocos/models.py:77-88](), [vocos/modules.py:63-86]()

### VocosResNetBackbone

The `VocosResNetBackbone` implements a backbone based on ResBlocks adapted from HiFi-GAN architecture, providing an alternative approach with dilated convolutions.

#### Architecture

```mermaid
flowchart TB
    subgraph "VocosResNetBackbone"
        Input["Input Features\n(B, C, L)"] --> Embed["Weight-Normalized Embedding Conv1d\n(kernel_size=3)"]
        Embed --> ResBlocks["ResBlocks\n(num_blocks)"]
        ResBlocks --> Transpose["Transpose\n(B, C, L) → (B, L, C)"]
        Transpose --> Output["Output Features\n(B, L, H)"]
    end
    
    subgraph "ResBlock1"
        RBInput["Block Input"] --> LReLU1["LeakyReLU"]
        LReLU1 --> DilatedConv["Dilated Conv\n(dilation=[1,3,5])"]
        DilatedConv --> LReLU2["LeakyReLU"]
        LReLU2 --> StandardConv["Standard Conv"]
        StandardConv --> Gamma["Layer Scale Gamma\n(optional)"]
        RBInput --> ResAdd["Residual Addition"]
        Gamma --> ResAdd
        ResAdd --> RBOutput["Block Output"]
    end
    
    ResBlocks -.-> RBInput
    RBOutput -.-> ResBlocks
```

Key components:

1. **Embedding Layer**: A weight-normalized 1D convolutional layer
2. **ResBlocks**: A sequence of `num_blocks` ResBlock1 modules, each containing:
   - Multiple dilated convolutions with different dilation rates
   - LeakyReLU activations
   - Residual connections
3. **Tensor Transposition**: Converts from channel-first to channel-last format for output

Unlike the `VocosBackbone`, this implementation doesn't support conditional generation but offers a different receptive field pattern through dilated convolutions.

Sources: [vocos/models.py:92-118](), [vocos/modules.py:89-191]()

## Building Blocks

### ConvNeXtBlock

The `ConvNeXtBlock` is the fundamental building block of the `VocosBackbone`. It adapts the ConvNeXt architecture for 1D audio signal processing:

```python
# Key parameters of ConvNeXtBlock
dim               # Number of input/output channels
intermediate_dim  # Hidden dimension for pointwise convolutions
layer_scale_init_value  # Initial value for layer scaling
adanorm_num_embeddings  # Optional number of embeddings for conditional generation
```

The block uses a combination of depthwise and pointwise convolutions, with a GELU activation in between, and employs residual connections.

Sources: [vocos/modules.py:8-60]()

### ResBlock1

The `ResBlock1` is the building block for the `VocosResNetBackbone`. It's adapted from HiFi-GAN V1 architecture:

```python
# Key parameters of ResBlock1
dim               # Number of input/output channels
kernel_size       # Size of convolutional kernels (default: 3)
dilation          # Dilation rates for convolutions (default: (1, 3, 5))
lrelu_slope       # Negative slope for LeakyReLU (default: 0.1)
layer_scale_init_value  # Initial value for layer scaling
```

Each ResBlock contains three pairs of convolutions with different dilation rates, allowing the model to capture patterns at various time scales.

Sources: [vocos/modules.py:89-191]()

### AdaLayerNorm

The `AdaLayerNorm` module provides conditional layer normalization based on a conditioning ID:

```python
# Key parameters of AdaLayerNorm
num_embeddings    # Number of different conditioning embeddings
embedding_dim     # Dimension of the embeddings
eps               # Small value for numerical stability
```

It applies standard layer normalization followed by a learned scale and shift operation based on the conditioning ID. This allows the model to adapt its processing based on bandwidth settings or other conditions.

Sources: [vocos/modules.py:63-86]()

## Feature Dimensions and Data Flow

```mermaid
flowchart LR
    Input["Input Features\n(B, C, L)"] --> Backbone["Backbone Model"]
    Backbone --> Output["Output Features\n(B, L, H)"]
    
    subgraph "Tensor Dimensions"
        B["B: Batch size"]
        C["C: Input channels\n(mel bands or EnCodec features)"]
        L["L: Sequence length\n(time frames)"]
        H["H: Hidden dimension\n(model dimension)"]
    end
```

The data flow through backbone models involves these transformations:

1. **Input**: Features of shape `(B, C, L)` from the feature extractor
   - For mel-spectrograms, C is the number of mel bands
   - For EnCodec, C is the number of feature dimensions

2. **Processing**: The backbone processes these features through multiple layers while maintaining the temporal dimension

3. **Output**: Features of shape `(B, L, H)` ready for the reconstruction head
   - The output is transposed to channel-last format
   - The hidden dimension H is determined by the backbone's configuration

Sources: [vocos/models.py:13-22](), [vocos/models.py:77-89](), [vocos/models.py:114-118]()

## Comparison Between Backbone Architectures

| Feature | VocosBackbone | VocosResNetBackbone |
|---------|--------------|---------------------|
| Base Architecture | ConvNeXt | ResNet/HiFi-GAN |
| Conditional Generation | Yes (with AdaLayerNorm) | No |
| Primary Convolution Type | Depthwise + Pointwise | Dilated |
| Activation Function | GELU | LeakyReLU |
| Receptive Field | Uniform (kernel size 7) | Multi-scale (varied dilations) |
| Weight Normalization | No | Yes |
| Implementation Complexity | Higher | Lower |

Both backbones preserve temporal resolution and can be effective for neural vocoding, but they offer different tradeoffs in terms of computational characteristics and flexibility.

Sources: [vocos/models.py:26-118](), [vocos/modules.py:8-191]()

## Practical Implementation Notes

- The `VocosBackbone` is generally the primary choice in Vocos, especially when conditional generation is needed
- The `layer_scale_init_value` parameter helps with training stability, especially in deeper networks
- When using the EnCodec pathway, the `bandwidth_id` parameter must be provided to `VocosBackbone.forward()`
- Both backbones support different model scales by adjusting the `dim` and number of layers/blocks

Sources: [vocos/models.py:26-118]()

---

# Page: Fourier Heads

# Fourier Heads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vocos/heads.py](vocos/heads.py)

</details>



This document describes the Fourier Heads component in the Vocos neural vocoder system. Fourier Heads are responsible for the final stage of audio synthesis, converting the spectral coefficients produced by the backbone network into time-domain audio waveforms through various inverse Fourier transform methods. For information about the backbone models that feed into these heads, see [Backbone Models](#2.2).

## Overview

The Fourier Heads represent a key innovation in the Vocos architecture. Unlike traditional neural vocoders that directly generate time-domain samples, Vocos generates spectral coefficients that are then efficiently converted to audio using inverse Fourier transforms. This approach offers advantages in both computational efficiency and audio quality.

```mermaid
graph TD
    subgraph "Fourier Head Architecture"
        FourierHead["FourierHead (Base Class)"] --> ISTFTHead["ISTFTHead"]
        FourierHead --> IMDCTSymExpHead["IMDCTSymExpHead"]
        FourierHead --> IMDCTCosHead["IMDCTCosHead"]
    end
```

Sources: [vocos/heads.py:11-23](), [vocos/heads.py:26-169]()

## Base Class: FourierHead

The `FourierHead` class serves as an abstract base class that defines the interface for all Fourier head implementations in Vocos. It establishes the contract that all concrete head implementations must follow.

```mermaid
classDiagram
    class FourierHead {
        +forward(x: Tensor) -> Tensor
    }
    note for FourierHead "Abstract base class for\ninverse Fourier modules"
    
    class ISTFTHead {
        -out: Linear
        -istft: ISTFT
        +__init__(dim, n_fft, hop_length, padding)
        +forward(x: Tensor) -> Tensor
    }
    
    class IMDCTSymExpHead {
        -out: Linear
        -imdct: IMDCT
        -clip_audio: bool
        +__init__(dim, mdct_frame_len, padding, sample_rate, clip_audio)
        +forward(x: Tensor) -> Tensor
    }
    
    class IMDCTCosHead {
        -out: Linear
        -imdct: IMDCT
        -clip_audio: bool
        +__init__(dim, mdct_frame_len, padding, clip_audio)
        +forward(x: Tensor) -> Tensor
    }
    
    FourierHead <|-- ISTFTHead
    FourierHead <|-- IMDCTSymExpHead
    FourierHead <|-- IMDCTCosHead
```

Sources: [vocos/heads.py:11-23]()

## Inverse Short-Time Fourier Transform (ISTFT) Head

The `ISTFTHead` class implements audio reconstruction using the Inverse Short-Time Fourier Transform (ISTFT). This head predicts the magnitude and phase of STFT coefficients, which are then converted back to the time domain through ISTFT.

### Implementation Details

The `ISTFTHead` takes the following parameters:
- `dim`: Hidden dimension of the model
- `n_fft`: Size of Fourier transform
- `hop_length`: Distance between neighboring sliding window frames
- `padding`: Type of padding ("center" or "same")

```mermaid
flowchart LR
    Input["Input Features\n(B, L, H)"] --> Linear["Linear Layer\n(H → n_fft+2)"]
    Linear --> Split["Split into\nMagnitude and Phase"]
    
    subgraph "Processing"
        Split --> MagProc["exp(Magnitude)\nclip max=1e2"]
        Split --> PhaseProc["cos(Phase), sin(Phase)"]
        MagProc & PhaseProc --> Complex["Construct Complex\nSpectrum\nS = mag * (x + 1j*y)"]
    end
    
    Complex --> ISTFT["ISTFT\nOperation"]
    ISTFT --> Output["Audio Waveform\n(B, T)"]
```

Sources: [vocos/heads.py:26-69]()

### Key Operations

1. **Linear transformation**: Converts backbone features to raw spectral parameters
2. **Parameter splitting**: Divides the output into magnitude and phase components
3. **Magnitude processing**: Applies exponential function and clipping to ensure stable values
4. **Complex spectrum construction**: Combines magnitude with complex phase representation
5. **ISTFT application**: Transforms complex spectrum to time-domain audio

Sources: [vocos/heads.py:44-69]()

## Inverse Modified Discrete Cosine Transform (IMDCT) with Symmetric Exponential

The `IMDCTSymExpHead` uses the Inverse Modified Discrete Cosine Transform (IMDCT) with a symmetric exponential function for audio reconstruction.

### Implementation Details

The `IMDCTSymExpHead` takes the following parameters:
- `dim`: Hidden dimension of the model
- `mdct_frame_len`: Length of the MDCT frame
- `padding`: Type of padding ("center" or "same")
- `sample_rate` (optional): Sample rate for perceptual scaling initialization
- `clip_audio` (optional): Whether to clip the audio output to [-1.0, 1.0]

```mermaid
flowchart LR
    Input["Input Features\n(B, L, H)"] --> Linear["Linear Layer\n(H → mdct_frame_len/2)"]
    
    subgraph "Processing"
        Linear --> SymExp["Symmetric Exponential\n(symexp)"]
        SymExp --> Clip["Clip Values\nmin=-1e2, max=1e2"]
    end
    
    Clip --> IMDCT["IMDCT\nOperation"]
    IMDCT --> OptClip["Optional\nAudio Clipping"]
    OptClip --> Output["Audio Waveform\n(B, T)"]
```

Sources: [vocos/heads.py:72-127]()

### Key Operations

1. **Linear transformation**: Converts backbone features to raw MDCT coefficients
2. **Symmetric exponential**: Applies the symexp function to the coefficients
3. **Value clipping**: Constrains coefficients to prevent numerical instability
4. **IMDCT application**: Transforms coefficients to time-domain audio
5. **Optional audio clipping**: Can limit audio to the [-1.0, 1.0] range

When `sample_rate` is provided, the head initializes the final linear layer with perceptual scaling based on the mel scale, which helps focus model capacity on perceptually important frequency ranges.

Sources: [vocos/heads.py:85-127]()

## IMDCT with Magnitude-Phase Parametrization

The `IMDCTCosHead` implements IMDCT using a magnitude-phase parametrization approach, where MDCT coefficients are modeled as the product of magnitude (exp(m)) and phase (cos(p)).

### Implementation Details

The `IMDCTCosHead` takes the following parameters:
- `dim`: Hidden dimension of the model
- `mdct_frame_len`: Length of the MDCT frame
- `padding`: Type of padding ("center" or "same")
- `clip_audio` (optional): Whether to clip the audio output to [-1.0, 1.0]

```mermaid
flowchart LR
    Input["Input Features\n(B, L, H)"] --> Linear["Linear Layer\n(H → mdct_frame_len)"]
    Linear --> Split["Split into\nMagnitude and Phase"]
    
    subgraph "Processing"
        Split --> MagProc["exp(Magnitude)\nclip max=1e2"]
        Split --> PhaseProc["cos(Phase)"]
        MagProc & PhaseProc --> Multiply["Multiply\nm * cos(p)"]
    end
    
    Multiply --> IMDCT["IMDCT\nOperation"]
    IMDCT --> OptClip["Optional\nAudio Clipping"]
    OptClip --> Output["Audio Waveform\n(B, T)"]
```

Sources: [vocos/heads.py:130-164]()

### Key Operations

1. **Linear transformation**: Converts backbone features to raw parameters
2. **Parameter splitting**: Divides the output into magnitude and phase components
3. **Magnitude processing**: Applies exponential function and clipping
4. **Phase processing**: Applies cosine function to phase values
5. **Parameter combination**: Multiplies magnitude and phase components
6. **IMDCT application**: Transforms the result to time-domain audio
7. **Optional audio clipping**: Can limit audio to the [-1.0, 1.0] range

Sources: [vocos/heads.py:147-164]()

## Comparison of Head Implementations

The following table summarizes the key differences between the three Fourier head implementations:

| Feature | ISTFTHead | IMDCTSymExpHead | IMDCTCosHead |
|---------|-----------|-----------------|--------------|
| Transform Type | Inverse Short-Time Fourier Transform | Inverse Modified Discrete Cosine Transform | Inverse Modified Discrete Cosine Transform |
| Parametrization | Magnitude-Phase (complex) | Symmetric Exponential | Magnitude-Phase (real) |
| Output Dimension | n_fft + 2 | mdct_frame_len / 2 | mdct_frame_len |
| Perceptual Scaling | No | Optional (with sample_rate) | No |
| Audio Clipping | No | Optional | Optional |

Sources: [vocos/heads.py:26-164]()

## Integration with Vocos Architecture

The Fourier Heads form the final component in the Vocos audio synthesis pipeline, converting the processed features from the backbone network into audio waveforms.

```mermaid
flowchart LR
    subgraph "Vocos Pipeline"
        Features["Input Features\n(Mel-spectrogram\nor EnCodec)"] --> FeatureExt["Feature\nExtractor"]
        FeatureExt --> Backbone["Backbone\nNetwork"]
        Backbone --> Head["Fourier Head"]
        Head --> Audio["Audio\nWaveform"]
    end
    
    subgraph "Fourier Head Types"
        Head -.- ISTFT["ISTFTHead"]
        Head -.- IMDCT1["IMDCTSymExpHead"]
        Head -.- IMDCT2["IMDCTCosHead"]
    end
```

Sources: [vocos/heads.py:11-164](), [README.md:6-9]()

The choice of Fourier head depends on the specific requirements of the audio synthesis task. The ISTFT head is commonly used with mel-spectrogram inputs, while the IMDCT variants offer alternative approaches that may be better suited for certain applications.

---

# Page: Discriminators

# Discriminators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vocos/discriminators.py](vocos/discriminators.py)
- [vocos/loss.py](vocos/loss.py)

</details>



This page describes the discriminator architectures used in the Vocos neural vocoder system. Discriminators are a crucial component in the GAN (Generative Adversarial Network) training framework, where they evaluate the quality of audio generated by the vocoder and provide feedback that helps improve generation quality.

For information about the reconstruction components that generate the audio waveforms, see [Fourier Heads](#2.3). For details on loss functions used with these discriminators, see [Loss Functions](#4.2).

## Architecture Overview

Vocos employs two types of discriminators:

1. **Period-based discriminators** - operate on waveform patterns at different time scales
2. **Resolution-based discriminators** - operate on spectral representations at different frequency resolutions

Both discriminator types are used simultaneously during training to provide comprehensive feedback on different aspects of the generated audio.

```mermaid
flowchart TD
    subgraph "Discriminator Architecture"
        MPD["MultiPeriodDiscriminator"]
        MRD["MultiResolutionDiscriminator"]
        
        MPD --> |contains| DP1["DiscriminatorP<br>period=2"]
        MPD --> |contains| DP2["DiscriminatorP<br>period=3"]
        MPD --> |contains| DP3["DiscriminatorP<br>period=5"]
        MPD --> |contains| DP4["DiscriminatorP<br>period=7"]
        MPD --> |contains| DP5["DiscriminatorP<br>period=11"]
        
        MRD --> |contains| DR1["DiscriminatorR<br>fft_size=2048"]
        MRD --> |contains| DR2["DiscriminatorR<br>fft_size=1024"]
        MRD --> |contains| DR3["DiscriminatorR<br>fft_size=512"]
    end
```

Sources: [vocos/discriminators.py:11-41](). [vocos/discriminators.py:103-140]()

## Multi-Period Discriminator

The `MultiPeriodDiscriminator` architecture evaluates audio quality by analyzing patterns at different time scales (periods). It contains multiple sub-discriminators, each focusing on a specific period length.

```mermaid
flowchart LR
    subgraph "MultiPeriodDiscriminator"
        direction TB
        Input["Input Audio<br>(real/generated)"] --> Reshape["Reshape based<br>on period"]
        Reshape --> Conv["2D Convolutional<br>layers"]
        Conv --> Output["Classification<br>Real/Fake"]
        
        CondInput["Optional<br>Bandwidth ID"] --> Embedding["Embedding<br>Layer"]
        Embedding --> Modulation["Feature<br>Modulation"]
        Conv --> Modulation
        Modulation --> Output
    end
```

Sources: [vocos/discriminators.py:11-41]()

### Period-based Sub-Discriminator

Each `DiscriminatorP` instance focuses on a specific period length and processes the audio using the following steps:

1. Reshape 1D audio into 2D by folding every `period` samples
2. Apply 2D convolutional layers with weight normalization
3. Extract feature maps at each layer for feature matching loss
4. Optionally apply conditional modulation based on bandwidth ID
5. Output classification score

```mermaid
sequenceDiagram
    participant A as "Audio Input"
    participant R as "Reshaper"
    participant C1 as "Conv2D Layer 1"
    participant C2 as "Conv2D Layer 2"
    participant C3 as "Conv2D Layer 3"
    participant C4 as "Conv2D Layer 4"
    participant C5 as "Conv2D Layer 5"
    participant CP as "Post Conv"
    participant E as "Embeddings (optional)"
    participant O as "Output"
    
    A->>R: Reshape to 2D (b, c, t/period, period)
    R->>C1: weight_norm(Conv2D), LeakyReLU
    C1->>C2: weight_norm(Conv2D), LeakyReLU
    C2->>C3: weight_norm(Conv2D), LeakyReLU
    C3->>C4: weight_norm(Conv2D), LeakyReLU
    C4->>C5: weight_norm(Conv2D), LeakyReLU
    C5->>CP: Final Conv2D
    
    alt Has Conditional Embedding
        E->>CP: Apply embedding modulation
    end
    
    CP->>O: Flatten, Return output + feature maps
```

The convolutional layer structure grows from 32 channels to 1024 channels, followed by a final 1×1 convolution to produce the output. Feature maps are collected for feature matching loss calculation.

Sources: [vocos/discriminators.py:44-100]()

## Multi-Resolution Discriminator

The `MultiResolutionDiscriminator` evaluates audio quality in the frequency domain using spectrograms of different resolutions. This complements the time-domain analysis of the multi-period discriminator.

```mermaid
flowchart LR
    subgraph "MultiResolutionDiscriminator"
        direction TB
        Input["Input Audio<br>(real/generated)"] --> Spectrograms["Compute Spectrograms<br>with different FFT sizes"]
        Spectrograms --> BandSplit["Split into<br>frequency bands"]
        BandSplit --> Conv["2D Convolutional<br>processing per band"]
        Conv --> Concat["Concatenate<br>band outputs"]
        Concat --> Output["Classification<br>Real/Fake"]
        
        CondInput["Optional<br>Bandwidth ID"] --> Embedding["Embedding<br>Layer"]
        Embedding --> Modulation["Feature<br>Modulation"]
        Concat --> Modulation
        Modulation --> Output
    end
```

Sources: [vocos/discriminators.py:103-140]()

### Resolution-based Sub-Discriminator

Each `DiscriminatorR` processes audio with these steps:

1. Compute complex spectrogram with a specific FFT window size
2. Split the spectrogram into frequency bands
3. Process each band with a stack of 2D convolutional layers
4. Concatenate outputs from all bands
5. Optionally apply conditional modulation based on bandwidth ID
6. Output classification score

The standard frequency bands used are:
- 0.0 to 0.1 × Nyquist frequency
- 0.1 to 0.25 × Nyquist frequency
- 0.25 to 0.5 × Nyquist frequency
- 0.5 to 0.75 × Nyquist frequency
- 0.75 to 1.0 × Nyquist frequency

This multi-band processing allows the discriminator to focus on different frequency regions independently.

Sources: [vocos/discriminators.py:143-211]()

## Conditional Discriminators

Both discriminator types support conditional generation through an embeddings mechanism. When `num_embeddings` is provided, each discriminator includes an embedding table that modulates features based on the provided bandwidth ID.

This allows the discriminators to adapt their criteria based on the intended audio quality level, which is particularly useful for bandwidth-adaptive models like the EnCodec-conditioned Vocos.

```mermaid
flowchart TD
    subgraph "Conditional Discriminator Process"
        Audio["Audio Input"] --> Features["Feature Extraction"]
        Features --> FeatMod["Feature Modulation"]
        BW["Bandwidth ID"] --> Embed["Embedding Lookup"]
        Embed --> FeatMod
        FeatMod --> Output["Discriminator Output"]
    end
```

The embedding weights are initialized to zeros, allowing the model to gradually learn the appropriate modulation for each bandwidth level during training.

Sources: [vocos/discriminators.py:65-67](). [vocos/discriminators.py:172-174]()

## Discriminator Forward Pass

When processing audio through the discriminators, both real (ground truth) and generated audio samples are evaluated simultaneously. The forward pass returns:

1. Discriminator outputs for real samples
2. Discriminator outputs for generated samples
3. Feature maps from each layer for real samples
4. Feature maps from each layer for generated samples

```mermaid
sequenceDiagram
    participant G as "Generated Audio"
    participant R as "Real Audio"
    participant MPD as "MultiPeriodDiscriminator"
    participant MRD as "MultiResolutionDiscriminator"
    participant L as "Loss Functions"
    
    G->>MPD: Forward Pass
    R->>MPD: Forward Pass
    MPD->>L: y_d_gs, fmap_gs (Generated)
    MPD->>L: y_d_rs, fmap_rs (Real)
    
    G->>MRD: Forward Pass
    R->>MRD: Forward Pass
    MRD->>L: y_d_gs, fmap_gs (Generated)
    MRD->>L: y_d_rs, fmap_rs (Real)
    
    L->>L: Calculate Generator Loss
    L->>L: Calculate Discriminator Loss
    L->>L: Calculate Feature Matching Loss
```

The returned values are used to compute the adversarial losses and feature matching loss, which guide the training of both the generator and discriminator networks.

Sources: [vocos/discriminators.py:26-41](). [vocos/discriminators.py:124-140]()

## Loss Functions for Discriminators

The discriminator components work with three main loss functions:

1. **Generator Loss** - Encourages the generator to produce audio that the discriminators classify as real
2. **Discriminator Loss** - Helps discriminators correctly classify real and generated samples
3. **Feature Matching Loss** - Ensures the generator produces features that match the statistics of real audio at each layer of the discriminators

The discriminator loss uses a hinge loss formulation, encouraging real samples to be classified with a score greater than or equal to 1, and generated samples with a score less than or equal to -1.

Sources: [vocos/loss.py:40-62](). [vocos/loss.py:64-93](). [vocos/loss.py:95-114]()

## Implementation Details

### Multi-Period Discriminator

```
MultiPeriodDiscriminator
├── DiscriminatorP (period=2)
├── DiscriminatorP (period=3)
├── DiscriminatorP (period=5)
├── DiscriminatorP (period=7)
└── DiscriminatorP (period=11)
```

Each `DiscriminatorP` has 5 convolutional layers with the following channel dimensions:
- 1 → 32
- 32 → 128
- 128 → 512
- 512 → 1024
- 1024 → 1024

Followed by a post-processing convolution: 1024 → 1

Sources: [vocos/discriminators.py:56-63](). [vocos/discriminators.py:69]()

### Multi-Resolution Discriminator

```
MultiResolutionDiscriminator
├── DiscriminatorR (window_length=2048)
├── DiscriminatorR (window_length=1024)
└── DiscriminatorR (window_length=512)
```

Each `DiscriminatorR` processes 5 frequency bands with a stack of convolutional layers. The bands are processed independently and then concatenated before the final classification.

Sources: [vocos/discriminators.py:120-122](). [vocos/discriminators.py:160-162]()

## Usage in Training

During training, both discriminator types are used together to provide comprehensive feedback to the generator. The discriminator outputs and feature maps are used to compute the adversarial and feature matching losses, which balance audio quality and realism.

Sources: [vocos/discriminators.py:26-41](). [vocos/discriminators.py:124-140]()

---

# Page: Using Pre-trained Models

# Using Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This page provides a comprehensive guide for loading and utilizing pre-trained Vocos models for high-quality audio synthesis. Vocos offers streamlined inference capabilities for converting acoustic features (such as mel-spectrograms or EnCodec tokens) to waveforms using pre-trained neural vocoder models.

For information about training your own models, see [Training Pipeline](#4).

## Overview of Pre-trained Models

Vocos provides official pre-trained models that are hosted on Hugging Face Hub:

| Model Name | Dataset | Training Iterations | Parameters | Purpose |
|------------|---------|---------------------|------------|---------|
| [charactr/vocos-mel-24khz](https://huggingface.co/charactr/vocos-mel-24khz) | LibriTTS | 1M | 13.5M | Mel-spectrogram to audio conversion |
| [charactr/vocos-encodec-24khz](https://huggingface.co/charactr/vocos-encodec-24khz) | DNS Challenge | 2M | 7.9M | EnCodec tokens to audio conversion |

These models are designed for 24 kHz audio synthesis with different input feature types.

Sources: [README.md:83-88]()

## Installation

Before using pre-trained models, you need to install Vocos:

```bash
# For inference only
pip install vocos

# For training and inference
pip install vocos[train]
```

Sources: [README.md:11-23]()

## Loading Pre-trained Models

The `Vocos` class provides the `from_pretrained` method that downloads and initializes models from Hugging Face Hub.

```python
from vocos import Vocos
import torch

# Load a pre-trained model
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

# If using GPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
vocos = vocos.to(device)
```

Behind the scenes, `from_pretrained` downloads the model configuration and weights, then constructs the appropriate feature extractor, backbone, and head components based on the downloaded configuration.

### Pre-trained Model Loading Process

```mermaid
flowchart TB
    subgraph "Vocos.from_pretrained()"
        Start["from_pretrained() Call"] --> DownloadConfig["Download config.yaml"]
        DownloadConfig --> DownloadModel["Download pytorch_model.bin"]
        DownloadModel --> CreateModel["Create model from config"]
        CreateModel --> LoadWeights["Load weights into model"]
        LoadWeights --> SetEval["Set model to eval mode"]
        SetEval --> ReturnModel["Return Vocos instance"]
    end
    
    ReturnModel --> Ready["Ready for inference"]
```

Sources: [vocos/pretrained.py:62-79]()

## Using Mel-Spectrogram Models

For converting mel-spectrograms to audio waveforms:

### Basic Inference

```python
import torch
from vocos import Vocos

# Load the mel-spectrogram model
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

# Create a random mel-spectrogram (replace with your actual mel-spectrogram)
# Shape: [batch_size, channels, time_steps]
mel = torch.randn(1, 100, 256)  # B, C, T

# Convert to audio
audio = vocos.decode(mel)
```

### Copy-Synthesis from Audio File

Copy-synthesis involves extracting features from existing audio and reconstructing it:

```python
import torchaudio

# Load audio file
y, sr = torchaudio.load("your_audio_file.wav")
if y.size(0) > 1:  # mix to mono if stereo
    y = y.mean(dim=0, keepdim=True)

# Resample to 24kHz (required for the pre-trained models)
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Copy-synthesis (extract features and reconstruct)
y_hat = vocos(y)
```

### Mel-Spectrogram Workflow

```mermaid
flowchart LR
    subgraph "Mel to Audio Workflow"
        MelInput["Mel-spectrogram<br>Input"] --> VocosModel["Vocos.from_pretrained<br>'charactr/vocos-mel-24khz'"]
        VocosModel --> DecodeMel["vocos.decode()"]
        DecodeMel --> AudioOutput["Audio Waveform"]
    end
    
    subgraph "Copy Synthesis"
        AudioInput["Original Audio"] --> Extract["Feature Extraction<br>vocos()"]
        Extract --> AudioOutput
    end
```

Sources: [README.md:27-50](), [vocos/pretrained.py:99-114]()

## Using EnCodec Models

The EnCodec-based models are designed to convert discrete audio tokens (as used in models like EnCodec, SoundStream, or Bark) to high-quality audio.

### Basic Inference

```python
from vocos import Vocos
import torch

# Load the EnCodec model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Create random audio tokens (replace with your actual tokens)
# Shape: [num_codebooks, time_steps] or [num_codebooks, batch_size, time_steps]
audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))

# Convert tokens to features
features = vocos.codes_to_features(audio_tokens)

# Specify bandwidth (0: 1.5kbps, 1: 3.0kbps, 2: 6.0kbps, 3: 12.0kbps)
bandwidth_id = torch.tensor([2])  # 6 kbps

# Convert to audio
audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

### Copy-Synthesis with EnCodec

```python
import torchaudio

# Load audio file
y, sr = torchaudio.load("your_audio_file.wav")
if y.size(0) > 1:  # mix to mono if stereo
    y = y.mean(dim=0, keepdim=True)

# Resample to 24kHz
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Copy-synthesis with bandwidth control
bandwidth_id = torch.tensor([2])  # 6 kbps
y_hat = vocos(y, bandwidth_id=bandwidth_id)
```

### EnCodec Workflow

```mermaid
flowchart LR
    subgraph "EnCodec Tokens to Audio Workflow"
        TokensInput["EnCodec<br>Tokens"] --> CodesToFeatures["vocos.codes_to_features()"]
        CodesToFeatures --> Features["Feature<br>Embeddings"]
        Features --> DecodeFeatures["vocos.decode()"]
        BandwidthID["bandwidth_id<br>Parameter"] --> DecodeFeatures
        DecodeFeatures --> AudioOutput["Audio Waveform"]
    end
    
    subgraph "Bandwidth Options"
        BW0["0: 1.5 kbps"] -.-> BandwidthID
        BW1["1: 3.0 kbps"] -.-> BandwidthID
        BW2["2: 6.0 kbps"] -.-> BandwidthID
        BW3["3: 12.0 kbps"] -.-> BandwidthID
    end
```

Sources: [README.md:52-77](), [vocos/pretrained.py:117-143]()

## Integration with Bark Text-to-Audio Model

Vocos can be integrated with the Bark text-to-audio model to improve the quality of generated audio. This allows you to:

1. Generate EnCodec tokens from text using Bark
2. Decode these tokens using Vocos instead of the default EnCodec decoder

### Integration Workflow

```mermaid
sequenceDiagram
    participant Text as "Text Prompt"
    participant Bark as "Bark Model"
    participant EnCodec as "EnCodec Decoder"
    participant Vocos as "Vocos Decoder"
    participant Audio as "Audio Output"
    
    Text->>Bark: text_to_semantic()
    Bark->>Bark: semantic_to_audio_tokens()
    
    Bark-->>EnCodec: audio_tokens
    EnCodec->>Audio: codec_decode()
    
    Bark-->>Vocos: audio_tokens
    Vocos->>Vocos: codes_to_features()
    Vocos->>Vocos: decode(features, bandwidth_id)
    Vocos->>Audio: Higher quality output
```

### Bark Integration Example

To integrate Bark with Vocos:

1. Install both libraries
   ```python
   !pip install git+https://github.com/suno-ai/bark.git
   !pip install vocos
   ```

2. Load both models
   ```python
   from bark import preload_models
   from vocos import Vocos
   import torch
   
   # Load Bark
   preload_models()
   
   # Load Vocos
   device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
   vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz").to(device)
   ```

3. Generate tokens with Bark and decode with Vocos
   ```python
   # Generate tokens with Bark
   from bark import text_to_semantic
   
   text_prompt = "Your text here"
   semantic_tokens = text_to_semantic(text_prompt, history_prompt=None)
   audio_tokens = semantic_to_audio_tokens(semantic_tokens, history_prompt=None)
   
   # Convert to torch tensor and move to device
   audio_tokens_torch = torch.from_numpy(audio_tokens).to(device)
   
   # Decode with Vocos
   features = vocos.codes_to_features(audio_tokens_torch)
   vocos_output = vocos.decode(features, bandwidth_id=torch.tensor([2], device=device))
   ```

4. Compare with EnCodec output
   ```python
   from bark.generation import codec_decode
   
   # Decode with EnCodec
   encodec_output = codec_decode(audio_tokens)
   ```

For a complete example, refer to the Bark+Vocos notebook in the repository.

Sources: [notebooks/Bark+Vocos.ipynb:20-256]()

## Technical Details of Inference Flow

The following diagram shows the internal architecture of Vocos during inference, illustrating how data flows through the model components:

```mermaid
flowchart TB
    subgraph "Vocos Architecture"
        Input["Input Features<br>(Mel or EnCodec)"] --> FeatureExtract["Feature Extractor<br>(MelSpectrogramFeatures or EncodecFeatures)"]
        FeatureExtract --> Backbone["Backbone Network<br>(VocosBackbone or VocosResNetBackbone)"]
        Backbone --> Head["Fourier Head<br>(ISTFTHead, IMDCTHead, etc.)"]
        Head --> Audio["Audio Waveform"]
    end
    
    subgraph "Key Methods"
        Forward["forward()<br>Copy-synthesis"] --> FeatureExtract
        Decode["decode()<br>Direct feature to audio"] --> Backbone
        CodesToFeatures["codes_to_features()<br>EnCodec tokens to features"] --> Input
    end
    
    subgraph "Conditional Parameters"
        BandwidthID["bandwidth_id<br>(For EnCodec models)"] --> Backbone
    end
```

### Key Components and Methods

1. **Feature Extractors**: Process input features (mel-spectrograms or EnCodec tokens)
2. **Backbone**: Neural network that transforms features into spectral coefficients
3. **Fourier Heads**: Convert spectral coefficients to audio waveforms using inverse Fourier transforms
4. **Key Methods**:
   - `forward()`: Performs copy-synthesis from audio input
   - `decode()`: Converts features directly to audio
   - `codes_to_features()`: Converts EnCodec tokens to feature embeddings

Sources: [vocos/pretrained.py:33-143]()

## Best Practices

1. **Input Format**:
   - Ensure audio input is mono and resampled to 24kHz
   - For mel-spectrograms, use the shape [batch_size, channels, time_steps]
   - For EnCodec tokens, use shape [num_codebooks, time_steps] or [num_codebooks, batch_size, time_steps]

2. **Bandwidth Selection**:
   - For EnCodec models, select the appropriate bandwidth_id:
     - 0: 1.5 kbps (lowest quality)
     - 1: 3.0 kbps
     - 2: 6.0 kbps (recommended for most use cases)
     - 3: 12.0 kbps (highest quality)

3. **Device Management**:
   - Move the model and inputs to the same device (CPU or GPU)
   - For GPU acceleration: `vocos = vocos.to("cuda")`

4. **Batch Processing**:
   - Models support batch processing for efficiency
   - Process multiple inputs simultaneously by using batched tensors

Sources: [README.md:27-77](), [notebooks/Bark+Vocos.ipynb:102-234]()

---

# Page: Mel-Spectrogram to Audio

# Mel-Spectrogram to Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



## Overview

This document explains how to convert mel-spectrograms to audio using the Vocos neural vocoder. Mel-spectrograms are time-frequency representations of audio that approximate human auditory perception. Vocos can efficiently transform these representations back into high-quality audio waveforms through a single forward pass.

For information on converting EnCodec tokens to audio, see [EnCodec to Audio](#3.2).

Sources: [README.md:27-50]()

## The Mel-to-Audio Pipeline

Vocos converts mel-spectrograms to audio through a streamlined process that uses Fourier-based neural vocoding, which is more efficient than traditional time-domain approaches.

```mermaid
flowchart LR
    subgraph "Mel-to-Audio Conversion Pipeline"
        MelInput["Mel-Spectrogram Input
        (B, C, T)"] --> VocosModel["Vocos.decode()"]
        VocosModel --> Backbone["backbone.forward()"]
        Backbone --> Head["head.forward()"]
        Head --> SpectralCoeffs["Spectral Coefficients"]
        SpectralCoeffs --> IFFT["Inverse Fourier Transform"]
        IFFT --> AudioOutput["Audio Waveform
        (B, T)"]
    end
    
    style MelInput font-weight:bold
    style AudioOutput font-weight:bold
```

The process follows these steps:
1. The mel-spectrogram features are passed to the Vocos model
2. The backbone network processes these features
3. The Fourier head generates spectral coefficients 
4. These coefficients are converted to audio waveforms through an inverse Fourier transform

Sources: [vocos/pretrained.py:99-114](), [README.md:6-9]()

## Loading a Pretrained Model

Vocos provides a pretrained model specifically optimized for mel-spectrogram to audio conversion.

```python
from vocos import Vocos

# Load the pretrained model optimized for mel-spectrograms
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")
```

The `"charactr/vocos-mel-24khz"` model was trained on the LibriTTS dataset for 1 million iterations and has 13.5M parameters.

Sources: [README.md:29-38](), [README.md:84-88]()

## Code Implementation Details

The Mel-spectrogram to audio conversion is implemented through the Vocos class architecture:

```mermaid
classDiagram
    class "Vocos" {
        +feature_extractor: FeatureExtractor
        +backbone: Backbone
        +head: FourierHead
        +from_pretrained(repo_id)
        +decode(features_input)
        +forward(audio_input)
    }
    
    class "MelSpectrogramFeatures" {
        +__call__(audio_input)
    }
    
    class "VocosBackbone" {
        +forward(x)
    }
    
    class "ISTFTHead" {
        +forward(x)
        +__call__(x)
    }
    
    "Vocos" --> "MelSpectrogramFeatures" : contains
    "Vocos" --> "VocosBackbone" : contains
    "Vocos" --> "ISTFTHead" : contains
```

The key methods for mel-spectrogram conversion are:

1. **decode()** - Takes mel-spectrogram features and produces audio output
2. **forward()** - Performs copy-synthesis from an audio input (extracts features then decodes)

Sources: [vocos/pretrained.py:33-44](), [vocos/pretrained.py:99-114](), [vocos/pretrained.py:82-97]()

## Converting Mel-Spectrograms to Audio

### Basic Conversion

To convert a mel-spectrogram tensor to audio:

```python
import torch
from vocos import Vocos

# Load model
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

# Create or load a mel-spectrogram (B, C, T) format
# B = batch size, C = mel channels, T = time frames
mel = torch.randn(1, 100, 256)  # Example random mel-spectrogram

# Convert to audio
audio = vocos.decode(mel)
```

The output `audio` is a tensor containing the reconstructed audio waveform.

Sources: [README.md:29-38]()

### Copy-Synthesis from Audio Files

To perform copy-synthesis (extracting mel-spectrograms from audio and reconstructing it):

```python
import torchaudio
from vocos import Vocos

# Load model
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

# Load audio file
y, sr = torchaudio.load("YOUR_AUDIO_FILE")
if y.size(0) > 1:  # mix to mono if needed
    y = y.mean(dim=0, keepdim=True)
    
# Resample to model sample rate
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Perform copy-synthesis
y_hat = vocos(y)
```

In copy-synthesis, Vocos internally:
1. Extracts mel-spectrogram features from the input audio
2. Reconstructs the audio from these features

Sources: [README.md:40-50]()

## Data Flow Diagram

The following diagram illustrates the detailed data flow during mel-spectrogram to audio conversion:

```mermaid
flowchart TD
    MelInput["Mel-Spectrogram Input
    (B, C, T)"] --> Decode["vocos.decode()"]
    
    subgraph "Backbone Processing"
        Decode --> BackboneProcessing["backbone.forward()
        Neural network processing"]
        BackboneProcessing --> EnhancedFeatures["Enhanced Features"]
    end
    
    subgraph "Fourier Head"
        EnhancedFeatures --> HeadProcessing["head.forward()"]
        HeadProcessing --> SpectralCoefficients["Spectral Coefficients"]
        SpectralCoefficients --> InverseFourier["Inverse Fourier Transform
        (ISTFT or IMDCT)"]
    end
    
    InverseFourier --> AudioOutput["Audio Output
    (B, T)"]
```

The mel-spectrogram features pass through the backbone network, which enhances the representation. The Fourier head then generates spectral coefficients, which are transformed into audio waveforms using an inverse Fourier transform (either ISTFT or IMDCT depending on the head configuration).

Sources: [vocos/pretrained.py:99-114](), [README.md:6-9]()

## Technical Considerations

- **Input Format**: Mel-spectrograms should be in shape (B, C, T) where B is batch size, C is number of mel bands (typically 100 for the pretrained model), and T is the time dimension.
  
- **Sample Rate**: The pretrained mel model operates at 24kHz. Input audio should be resampled to this rate when performing copy-synthesis.
  
- **Channels**: The model expects mono audio. Multi-channel audio should be converted to mono before processing.

- **Memory Efficiency**: Vocos processes mel-spectrograms in a single forward pass, making it computationally efficient compared to autoregressive vocoders.

Sources: [README.md:40-50](), [README.md:84-88]()

## Integration with Other Components

Vocos can be integrated into larger audio generation pipelines. While this page focuses on mel-spectrogram to audio conversion, it's worth noting that Vocos can also be used with:

- Text-to-speech systems that generate mel-spectrograms
- Audio enhancement systems for improving audio quality
- Other audio models that operate in the mel-spectrogram domain

For integration with the Bark text-to-audio model, see [Integration with Bark](#3.3).

Sources: [README.md:79-81]()

---

# Page: EnCodec to Audio

# EnCodec to Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This page explains how to use Vocos to convert EnCodec audio tokens to high-quality audio waveforms. EnCodec is a neural audio codec that compresses audio into discrete tokens. Vocos provides an alternative decoder that can transform these tokens back into audio with enhanced quality, particularly at lower bitrates. For converting mel-spectrograms to audio instead, see [Mel-Spectrogram to Audio](#3.1).

## Overview

EnCodec tokens are discrete representations of audio that can be generated by neural audio models like Meta's EnCodec encoder or Suno's Bark text-to-audio model. Vocos offers a specialized pre-trained model (`charactr/vocos-encodec-24khz`) that can reconstruct these tokens back into high-quality audio waveforms while providing control over the bandwidth (bitrate) of the reconstruction.

```mermaid
flowchart LR
    subgraph "EnCodec to Audio Pipeline"
        direction LR
        encoder["Audio Encoder<br>(e.g., EnCodec, Bark)"] --> tokens["EnCodec Tokens<br>(Discrete Codes)"]
        tokens --> codes_to_features["codes_to_features()<br>Embeds tokens to features"]
        codes_to_features --> features["Continuous Features"]
        features --> decode["decode()<br>Neural reconstruction"]
        bandwidth["bandwidth_id<br>[1.5, 3.0, 6.0, 12.0] kbps"] --> decode
        decode --> audio["Audio Waveform"]
    end
```

Sources: [README.md:52-65](), [vocos/pretrained.py:116-143]()

## Using Vocos with EnCodec Tokens

### Loading the Pre-trained Model

To use Vocos for EnCodec token decoding, first load the specialized pre-trained model:

```python
from vocos import Vocos
import torch

# Load the pre-trained EnCodec model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")
```

Sources: [README.md:58](), [vocos/pretrained.py:62-79]()

### Converting Tokens to Audio

Once you have EnCodec tokens (from any compatible source), you can convert them to audio in two steps:

1. Convert tokens to continuous features
2. Decode features to audio with bandwidth control

```mermaid
graph TD
    subgraph "Code to Audio Process"
        direction TB
        audio_tokens["audio_tokens<br>Shape: (K, L) or (K, B, L)"] --> codes_to_features["vocos.codes_to_features()"]
        codes_to_features --> features["features<br>Shape: (B, C, L)"]
        features --> decode["vocos.decode()"]
        bandwidth_id["bandwidth_id<br>Tensor value 0-3"] --> decode
        decode --> audio["Audio Waveform<br>Shape: (B, T)"]
    end

    subgraph "Dimensions Legend"
        direction LR
        k["K: Number of codebooks"] 
        b["B: Batch size"]
        c["C: Feature dimension"]
        l["L: Sequence length"]
        t["T: Waveform length"]
    end
```

Sources: [README.md:60-64](), [vocos/pretrained.py:116-143](), [vocos/pretrained.py:99-114]()

### Code Example

Here's a complete example of converting EnCodec tokens to audio:

```python
import torch
from vocos import Vocos

# Load pre-trained model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Example: Random tokens (8 codebooks, 200 frames)
audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))

# Step 1: Convert tokens to features
features = vocos.codes_to_features(audio_tokens)

# Step 2: Decode features to audio with bandwidth control
bandwidth_id = torch.tensor([2])  # 6 kbps
audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:60-64]()

## Bandwidth Control

A key feature of Vocos is the ability to control the bandwidth (bitrate) of the audio reconstruction. The `bandwidth_id` parameter corresponds to different bitrates:

| bandwidth_id | Bitrate (kbps) |
|--------------|----------------|
| 0            | 1.5            |
| 1            | 3.0            |
| 2            | 6.0            |
| 3            | 12.0           |

Higher bandwidth_id values result in higher quality audio but require more bandwidth. This allows for flexibility in applications with different quality vs. bandwidth requirements.

Sources: [README.md:54-55]()

## Copy-Synthesis from Audio Files

You can also perform copy-synthesis directly from audio files, which extracts and quantizes features with EnCodec, then reconstructs them with Vocos in a single forward pass:

```python
import torchaudio
from vocos import Vocos

# Load pre-trained model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Load and prepare audio file
y, sr = torchaudio.load("your_audio_file.wav")
if y.size(0) > 1:  # mix to mono
    y = y.mean(dim=0, keepdim=True)
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Copy-synthesis with bandwidth control
bandwidth_id = torch.tensor([2])  # 6 kbps
y_hat = vocos(y, bandwidth_id=bandwidth_id)
```

Sources: [README.md:70-76]()

## Integration with Bark Text-to-Audio Model

Vocos can be integrated with Suno's Bark text-to-audio model to enhance the quality of generated speech. Bark generates EnCodec tokens from text, which can then be decoded by Vocos instead of the default EnCodec decoder.

```mermaid
graph TD
    subgraph "Bark + Vocos Pipeline"
        direction TB
        text["Text Prompt"] --> text_to_semantic["Bark: text_to_semantic()"]
        text_to_semantic --> semantic_tokens["Semantic Tokens"]
        semantic_tokens --> semantic_to_audio_tokens["semantic_to_audio_tokens()"]
        semantic_to_audio_tokens --> audio_tokens["EnCodec Tokens"]
        
        subgraph "Decoder Options"
            audio_tokens --> encodec_decoder["EnCodec Decoder<br>codec_decode()"]
            audio_tokens --> vocos_decoder["Vocos Decoder"]
            
            vocos_decoder --> codes_to_features["vocos.codes_to_features()"]
            codes_to_features --> features["Features"]
            features --> decode["vocos.decode()"]
            bandwidth_id["bandwidth_id"] --> decode
        end
        
        encodec_decoder --> encodec_audio["Audio Output (EnCodec)"]
        decode --> vocos_audio["Audio Output (Vocos)"]
    end
```

Sources: [notebooks/Bark+Vocos.ipynb:134-159](), [notebooks/Bark+Vocos.ipynb:228-235]()

### Bark+Vocos Example

Here's a simplified example of the Bark+Vocos integration:

```python
import torch
from bark import text_to_semantic
from vocos import Vocos

# Load pre-trained Vocos
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Generate semantic tokens with Bark
text_prompt = "This is an example of text-to-speech synthesis."
semantic_tokens = text_to_semantic(text_prompt)

# Convert semantic tokens to audio tokens
audio_tokens = semantic_to_audio_tokens(semantic_tokens)
audio_tokens_torch = torch.from_numpy(audio_tokens)

# Process with Vocos
features = vocos.codes_to_features(audio_tokens_torch)
bandwidth_id = torch.tensor([2])  # 6 kbps
audio_output = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [notebooks/Bark+Vocos.ipynb:174-181](), [notebooks/Bark+Vocos.ipynb:228-234]()

## Under the Hood

### EnCodec Features Extraction

The `codes_to_features` method converts EnCodec discrete tokens into continuous features by embedding them using the codebook weights:

```mermaid
graph TB
    subgraph "codes_to_features Implementation"
        direction TB
        codes["codes<br>Shape: (K, B, L)"] --> offset["Add offsets<br>(n_bins * codebook_index)"]
        offset --> embeddings_idxs["embeddings_idxs<br>Shape: (K, B, L)"]
        codebook_weights["codebook_weights<br>From EnCodec model"] --> embedding["Embedding Lookup"]
        embeddings_idxs --> embedding
        embedding --> sum["Sum across codebooks"]
        sum --> transpose["Transpose dimensions<br>(B, L, C) → (B, C, L)"]
        transpose --> features["features<br>Shape: (B, C, L)"]
    end
```

Sources: [vocos/pretrained.py:116-143]()

The `codes_to_features` method:
1. Takes tokens as input (shape: K×L or K×B×L, where K is the number of codebooks)
2. Adds offsets based on the codebook index and number of bins
3. Looks up embeddings from the codebook weights
4. Sums the embeddings across codebooks
5. Transposes the dimensions to the format expected by the backbone (B×C×L)

### Decoding Process

The `decode` method processes features through the backbone network and then through the Fourier head to generate audio:

```mermaid
graph TB
    subgraph "Vocos Decode Pipeline"
        direction TB
        features["features<br>Shape: (B, C, L)"] --> backbone["backbone<br>Neural Network"]
        bandwidth_id["bandwidth_id<br>Controls conditional generation"] --> backbone
        backbone --> spectral["Spectral Coefficients"]
        spectral --> head["Fourier Head<br>(ISTFTHead)"]
        head --> audio["Audio Waveform<br>Shape: (B, T)"]
    end
```

Sources: [vocos/pretrained.py:99-114]()

The backbone network may use adaptive layer normalization (AdaLayerNorm) to condition the generation on the bandwidth ID, allowing quality-bandwidth tradeoffs.

## Conclusion

Vocos provides a powerful alternative decoder for EnCodec tokens, offering enhanced audio quality and bandwidth control. This makes it particularly useful for applications requiring:

1. High-quality audio reconstruction from compressed tokens
2. Integration with text-to-audio models like Bark
3. Flexible bandwidth control for different deployment scenarios

For more advanced topics related to conditional generation with EnCodec, see [Conditional Generation](#5.2).

---

# Page: Integration with Bark

# Integration with Bark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



## Purpose and Overview

This document explains how to integrate Vocos with the Bark text-to-audio generative model, enabling high-quality text-to-speech synthesis. Bark generates discrete audio tokens from text, which can be decoded into audio using either EnCodec (its original decoder) or Vocos. This integration focuses on using Vocos as an alternative decoder, potentially offering improved audio quality and characteristics compared to the default EnCodec decoder.

For information about using Vocos with mel-spectrograms directly, see [Mel-Spectrogram to Audio](#3.1). For using EnCodec tokens independently, see [EnCodec to Audio](#3.2).

## Integration Architecture

The integration combines Bark's text-to-tokens generation capabilities with Vocos's neural vocoding abilities, creating a complete text-to-audio pipeline.

```mermaid
flowchart LR
    subgraph "Bark Text-to-Audio Model"
      text["Text Prompt"] --> text_to_semantic["text_to_semantic()"]
      text_to_semantic --> semantic_tokens["Semantic Tokens"]
      semantic_tokens --> semantic_to_audio_tokens["semantic_to_audio_tokens()"]
      semantic_to_audio_tokens --> audio_tokens["EnCodec Audio Tokens"]
    end

    subgraph "Audio Decoding Options"
      audio_tokens --> EnCodec["EnCodec Decoder<br>codec_decode()"]
      audio_tokens --> Vocos_path["Vocos Decoder"]
      
      subgraph "Vocos Processing"
        Vocos_path --> codes_to_features["vocos.codes_to_features()"]
        codes_to_features --> features["Feature Embeddings"]
        features --> vocos_decode["vocos.decode()<br>with bandwidth_id"]
        vocos_decode --> audio_vocos["Vocos Audio Output"]
      end
      
      EnCodec --> audio_encodec["EnCodec Audio Output"]
    end
    
    audio_encodec --> resampling["Resample to 44.1kHz"]
    audio_vocos --> resampling
    resampling --> final_audio["Final Audio Output"]

    classDef bark fill:#f9f,stroke:#333,stroke-width:2px;
    classDef vocos fill:#bbf,stroke:#333,stroke-width:2px;
    class text_to_semantic,semantic_to_audio_tokens bark;
    class codes_to_features,vocos_decode vocos;
```

Sources: [notebooks/Bark+Vocos.ipynb:129-159](), [notebooks/Bark+Vocos.ipynb:174-181](), [vocos/pretrained.py:117-143](), [notebooks/Bark+Vocos.ipynb:228-235]()

## Implementation Components

The implementation consists of three main components working together:

1. **Bark Text-to-Tokens Generation**: Converts text into semantic tokens and then into EnCodec audio tokens
2. **Vocos Token Decoding**: Transforms EnCodec tokens into audio using Vocos's neural vocoder
3. **Audio Post-Processing**: Optional resampling for better playback quality

```mermaid
classDiagram
    class Vocos {
        +from_pretrained(repo_id)
        +codes_to_features(codes)
        +decode(features, bandwidth_id)
    }
    
    class BarkFunctions {
        +text_to_semantic(text_prompt)
        +semantic_to_audio_tokens(semantic_tokens)
        +codec_decode(audio_tokens)
    }
    
    class IntegrationWorkflow {
        +text_prompt
        +semantic_tokens
        +audio_tokens
        +features
        +vocos_output
        +encodec_output
    }
    
    IntegrationWorkflow --> Vocos : uses
    IntegrationWorkflow --> BarkFunctions : uses
    
    note for Vocos "From vocos.pretrained module"
    note for BarkFunctions "From bark.generation module"
```

Sources: [vocos/pretrained.py:33-143](), [notebooks/Bark+Vocos.ipynb:134-159]()

## Setting Up the Integration

To use Bark with Vocos, you need to install both packages and load their respective models:

1. **Installation**:
   ```
   pip install git+https://github.com/suno-ai/bark.git
   pip install vocos
   ```

2. **Loading models**:
   ```python
   # Load Bark models
   from bark import preload_models
   preload_models()
   
   # Load Vocos model
   from vocos import Vocos
   import torch
   
   device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
   vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz").to(device)
   ```

Sources: [notebooks/Bark+Vocos.ipynb:62-64](), [notebooks/Bark+Vocos.ipynb:83-109]()

## Integration Process

### Step 1: Define Helper Function

Create a helper function that extends Bark's functionality to extract audio tokens:

```python
def semantic_to_audio_tokens(
    semantic_tokens,
    history_prompt=None,
    temp=0.7,
    silent=False,
    output_full=False,
):
    coarse_tokens = generate_coarse(
        semantic_tokens, history_prompt=history_prompt, temp=temp, silent=silent, use_kv_caching=True
    )
    fine_tokens = generate_fine(coarse_tokens, history_prompt=history_prompt, temp=0.5)
    
    if output_full:
        full_generation = {
            "semantic_prompt": semantic_tokens,
            "coarse_prompt": coarse_tokens,
            "fine_prompt": fine_tokens,
        }
        return full_generation
    return fine_tokens
```

Sources: [notebooks/Bark+Vocos.ipynb:134-159]()

### Step 2: Generate Audio Tokens from Text

Use Bark to convert text to semantic tokens, and then to audio tokens:

```python
from bark import text_to_semantic

text_prompt = "Your text here"
history_prompt = None  # Optional voice preset

# Generate semantic tokens from text
semantic_tokens = text_to_semantic(text_prompt, history_prompt=history_prompt, temp=0.7)

# Convert semantic tokens to audio tokens
audio_tokens = semantic_to_audio_tokens(semantic_tokens, history_prompt=history_prompt, temp=0.7)
```

Sources: [notebooks/Bark+Vocos.ipynb:174-181]()

### Step 3: Decode with Vocos

Convert the audio tokens to audio using Vocos:

```python
# Convert to PyTorch tensor and move to device
audio_tokens_torch = torch.from_numpy(audio_tokens).to(device)

# Convert tokens to features
features = vocos.codes_to_features(audio_tokens_torch)

# Decode features to audio with bandwidth control
vocos_output = vocos.decode(features, bandwidth_id=torch.tensor([2], device=device))  # 6 kbps

# Optional: Resample for better playback quality
import torchaudio
vocos_output = torchaudio.functional.resample(vocos_output, orig_freq=24000, new_freq=44100).cpu()
```

Sources: [notebooks/Bark+Vocos.ipynb:228-234](), [vocos/pretrained.py:117-143](), [vocos/pretrained.py:99-114]()

### Step 4: Compare with EnCodec (Optional)

For comparison, you can also decode the same tokens using EnCodec:

```python
from bark.generation import codec_decode

# Decode with EnCodec
encodec_output = codec_decode(audio_tokens)

# Optional: Resample for better playback quality
encodec_output = torchaudio.functional.resample(
    torch.from_numpy(encodec_output), orig_freq=24000, new_freq=44100
)
```

Sources: [notebooks/Bark+Vocos.ipynb:204-209]()

## Key API Methods

The integration relies on several key methods:

1. **`Vocos.from_pretrained(repo_id)`**: Loads a pre-trained Vocos model from Hugging Face Hub.
   - Implementation in [vocos/pretrained.py:63-79]()

2. **`vocos.codes_to_features(codes)`**: Converts EnCodec tokens to feature embeddings.
   - Expects tensor of shape `(K, L)` or `(K, B, L)`, where K is the number of codebooks, B is batch size, and L is sequence length
   - Returns features of shape `(B, C, L)`, where C is the feature dimension
   - Implementation in [vocos/pretrained.py:117-143]()

3. **`vocos.decode(features, bandwidth_id)`**: Decodes features to audio waveform.
   - Takes features from `codes_to_features()` and an optional bandwidth_id for quality control
   - Returns audio tensor of shape `(B, T)`, where T is the waveform length
   - Implementation in [vocos/pretrained.py:99-114]()

## Bandwidth Control

Vocos supports different bandwidth settings through the `bandwidth_id` parameter:

| bandwidth_id | Bandwidth | Audio Quality |
|--------------|-----------|---------------|
| 0            | 1.5 kbps  | Lowest        |
| 1            | 3 kbps    | Medium        |
| 2            | 6 kbps    | Highest       |

Default setting in the example is `bandwidth_id=2` (6 kbps), which provides the highest quality.

Sources: [notebooks/Bark+Vocos.ipynb:231]()

## Complete Integration Example

Below is the complete flow for integrating Bark with Vocos:

```mermaid
sequenceDiagram
    participant User
    participant Bark
    participant Vocos
    participant Audio

    User->>Bark: text_prompt
    Bark->>Bark: text_to_semantic()
    Bark->>Bark: semantic_to_audio_tokens()
    Bark-->>Vocos: audio_tokens
    Vocos->>Vocos: codes_to_features(audio_tokens)
    Vocos->>Vocos: decode(features, bandwidth_id)
    Vocos-->>Audio: audio_waveform
    Audio->>Audio: resample(24kHz to 44.1kHz)
    Audio-->>User: final_audio_output
```

Sources: [notebooks/Bark+Vocos.ipynb:174-235]()

## Advantages of Using Vocos with Bark

1. **Quality Control**: Adjustable bandwidth settings for different quality/size trade-offs
2. **Potential Quality Improvements**: Vocos may provide higher quality audio reconstruction than EnCodec for certain content
3. **Flexibility**: The integration allows comparing both decoders using the same source tokens

Sources: [notebooks/Bark+Vocos.ipynb:35-44]()

## Saving the Output

Both EnCodec and Vocos outputs can be saved to audio files:

```python
torchaudio.save("encodec.mp3", encodec_output[None, :], 44100, compression=128)
torchaudio.save("vocos.mp3", vocos_output, 44100, compression=128)
```

Sources: [notebooks/Bark+Vocos.ipynb:254-255]()

This integration opens up possibilities for experimenting with different vocoding approaches while leveraging Bark's powerful text-to-tokens generation capabilities.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vocos/experiment.py](vocos/experiment.py)

</details>



This document provides a detailed overview of the Vocos training process, explaining how to train both standard mel-spectrogram and EnCodec-based neural vocoders. For information about using pre-trained models, see [Using Pre-trained Models](#3).

## Overview of the Training Pipeline

Vocos employs a GAN-based training pipeline implemented using PyTorch Lightning. The training process consists of alternating between discriminator and generator updates, with an optional pre-training phase using only mel-spectrogram reconstruction loss.

```mermaid
flowchart TD
    subgraph "Vocos Training Pipeline"
        Config["Configuration Setup"] --> DataPrep["Data Preparation"]
        DataPrep --> Train["Training Process"]
        Train --> Evaluate["Evaluation"]
        
        subgraph "Training Process Details"
            PretrainPhase["Mel-only Pretraining"] --> AdversarialPhase["Adversarial GAN Training"]
            AdversarialPhase --> |"Alternating Updates"| DiscStep["Discriminator Step"]
            AdversarialPhase --> |"Alternating Updates"| GenStep["Generator Step"]
        end
    end
```

Sources: [README.md:90-106](), [vocos/experiment.py:96-188]()

## Training Architecture

The Vocos training pipeline is implemented through experiment classes that coordinate the interaction between model components, loss functions, and optimization processes.

```mermaid
classDiagram
    class VocosExp {
        +feature_extractor: FeatureExtractor
        +backbone: Backbone
        +head: FourierHead
        +multiperioddisc: MultiPeriodDiscriminator
        +multiresddisc: MultiResolutionDiscriminator
        +disc_loss: DiscriminatorLoss
        +gen_loss: GeneratorLoss
        +feat_matching_loss: FeatureMatchingLoss
        +melspec_loss: MelSpecReconstructionLoss
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class VocosEncodecExp {
        +training_step()
        +validation_step()
        +validation_epoch_end()
    }
    
    VocosEncodecExp --|> VocosExp
    
    class FeatureExtractor {
        <<interface>>
    }
    
    class Backbone {
        <<interface>>
    }
    
    class FourierHead {
        <<interface>>
    }
    
    VocosExp *-- FeatureExtractor
    VocosExp *-- Backbone
    VocosExp *-- FourierHead
```

Sources: [vocos/experiment.py:18-307](), [vocos/experiment.py:308-371]()

## Experiment Classes

Vocos provides two main experiment classes for different training scenarios:

1. **VocosExp**: Base experiment class for training standard mel-spectrogram vocoders
2. **VocosEncodecExp**: Specialized experiment class for training conditional GANs with EnCodec tokens

### Base VocosExp Class

The `VocosExp` class handles the core training logic, including:

- Coordinating discriminator and generator updates
- Managing loss functions and their coefficients
- Configuring optimizers and learning rate schedulers
- Handling validation and metric calculation
- Logging training artifacts (audio samples, spectrograms)

Key parameters for the `VocosExp` class:

| Parameter | Description |
|-----------|-------------|
| `feature_extractor` | Instance of a `FeatureExtractor` to extract features from audio |
| `backbone` | Neural network backbone model that processes features |
| `head` | Fourier head component that generates spectral coefficients |
| `sample_rate` | Audio sampling rate |
| `initial_learning_rate` | Starting learning rate for optimizers |
| `num_warmup_steps` | Steps for learning rate warmup |
| `mel_loss_coeff` | Weight for mel-spectrogram loss (default: 45) |
| `mrd_loss_coeff` | Weight for multi-resolution discriminator loss (default: 1.0) |
| `pretrain_mel_steps` | Steps to pre-train without GAN objective (default: 0) |
| `decay_mel_coeff` | Whether to decay mel loss coefficient over time (default: False) |
| `evaluate_utmos`, `evaluate_pesq`, `evaluate_periodicty` | Flags for evaluation metrics |

Sources: [vocos/experiment.py:18-80]()

### VocosEncodecExp Class

The `VocosEncodecExp` class extends `VocosExp` to function as a conditional GAN:

- It manages additional `bandwidth_id` parameters for EnCodec
- Uses conditional discriminators that account for bandwidth settings
- Randomly selects bandwidth settings during training
- Uses a fixed bandwidth setting during validation

Sources: [vocos/experiment.py:308-371]()

## Training Process Flow

The training process alternates between updating the discriminator and generator components:

```mermaid
flowchart TD
    subgraph "Training Step"
        direction TB
        Input["Audio Input"] --> FeatExtract["Feature Extraction"]
        FeatExtract --> Backbone["Backbone Processing"]
        Backbone --> Head["Fourier Head"]
        Head --> AudioHat["Generated Audio"]
        
        AudioHat --> DiscrimUpdate["Discriminator Update (step 1)"]
        Input --> DiscrimUpdate
        
        AudioHat --> GenUpdate["Generator Update (step 2)"]
        Input --> GenUpdate
        
        DiscrimUpdate --> Loss1["Discriminator Losses<br>- Multi-Period Loss<br>- Multi-Resolution Loss"]
        GenUpdate --> Loss2["Generator Losses<br>- Adversarial Loss<br>- Feature Matching Loss<br>- Mel-Spectrogram Loss"]
    end
```

Sources: [vocos/experiment.py:103-188]()

### Discriminator Update

The discriminator step:
1. Generates audio using the current generator parameters (with gradient detached)
2. Passes real and generated audio through both discriminators (multi-period and multi-resolution)
3. Calculates discriminator losses
4. Updates discriminator parameters

Sources: [vocos/experiment.py:107-126]()

### Generator Update

The generator step:
1. Generates audio using the current generator parameters
2. Passes real and generated audio through both discriminators
3. Calculates generator adversarial losses
4. Calculates feature matching losses
5. Calculates mel-spectrogram reconstruction loss
6. Combines losses with appropriate coefficients
7. Updates generator parameters (feature extractor, backbone, head)

Sources: [vocos/experiment.py:129-188]()

## Pre-training Phase

Vocos supports an optional pre-training phase where only mel-spectrogram reconstruction loss is used, without adversarial training:

1. During the first `pretrain_mel_steps` steps, the discriminator is not trained
2. Generator updates use only mel-spectrogram loss
3. After pre-training, adversarial training begins with both discriminator and generator updates

This helps stabilize training by first learning a basic mapping before introducing the complexity of adversarial training.

Sources: [vocos/experiment.py:288-292]()

## Loss Functions

Vocos training employs multiple loss functions:

| Loss Type | Purpose |
|-----------|---------|
| Discriminator Loss | Trains discriminators to distinguish real from generated audio |
| Generator Loss | Adversarial loss to fool the discriminators |
| Feature Matching Loss | Encourages generator to match internal discriminator features |
| Mel-Spectrogram Reconstruction Loss | Ensures spectral fidelity to original audio |

The total generator loss is a weighted combination of these losses:

```
loss = loss_gen_mp + mrd_loss_coeff * loss_gen_mrd + loss_fm_mp + mrd_loss_coeff * loss_fm_mrd + mel_loss_coeff * mel_loss
```

Sources: [vocos/experiment.py:153-159](), [vocos/experiment.py:62-65]()

## Optimizers and Learning Rate Scheduling

Vocos uses separate optimizers for the discriminator and generator components:

1. **Discriminator Optimizer**: Updates discriminator parameters
2. **Generator Optimizer**: Updates feature extractor, backbone, and head parameters

Both optimizers use AdamW with:
- Learning rate: Configured via `initial_learning_rate`
- Betas: (0.8, 0.9)
- Scheduler: Cosine with warmup

Sources: [vocos/experiment.py:70-95]()

## Validation and Metrics

During validation, Vocos evaluates model performance using:

1. **Mel-spectrogram Loss**: Basic fidelity metric
2. **Optional Audio Quality Metrics**:
   - UTMOS score (Mean Opinion Score prediction)
   - PESQ score (Perceptual Evaluation of Speech Quality)
   - Periodicity metrics (periodicity loss, pitch loss, F1 score)

The validation process also logs:
- Original and generated audio samples
- Original and generated mel-spectrograms
- Quantitative metrics

Sources: [vocos/experiment.py:190-279]()

## Getting Started with Training

To start training a Vocos model:

1. **Prepare Data**: Create file lists for training and validation sets
   ```bash
   find $TRAIN_DATASET_DIR -name *.wav > filelist.train
   find $VAL_DATASET_DIR -name *.wav > filelist.val
   ```

2. **Configure Training**: Prepare a configuration YAML file with model architecture, training parameters, and file paths

3. **Launch Training**: Run the training script with your configuration
   ```bash
   python train.py -c configs/vocos.yaml
   ```

Sources: [README.md:90-106]()

## EnCodec-based Conditional Training

When training an EnCodec-based Vocos model:

```mermaid
flowchart TB
    subgraph "EnCodec Training Process"
        Input["Audio Input"] --> EncodecExt["EnCodec Feature Extraction"]
        EncodecExt --> RandomBW["Random Bandwidth Selection"]
        RandomBW --> Backbone["Backbone with AdaLayerNorm"]
        Backbone --> Head["Fourier Head"]
        Head --> Output["Audio Output"]
        
        BandwidthID["Bandwidth ID"] --> RandomBW
        BandwidthID --> CondDisc["Conditional Discriminators"]
        
        Output --> CondDisc
        Input --> CondDisc
        
        CondDisc --> Loss["Loss Calculation"]
    end
```

Key differences from standard training:
1. Uses conditional discriminators that account for bandwidth settings
2. Randomly selects a bandwidth ID during each training step
3. Uses a fixed bandwidth ID (typically the highest quality) during validation
4. Includes EnCodec reference audio during validation for comparison

Sources: [vocos/experiment.py:308-371]()

## Training Configuration Options

A typical Vocos training configuration includes:

1. **Model Architecture**:
   - Feature extractor type and parameters
   - Backbone model type and parameters
   - Fourier head type and parameters

2. **Training Parameters**:
   - Batch size and number of steps
   - Learning rate and warmup steps
   - Loss coefficients
   - Pre-training steps
   - Evaluation metrics

3. **Data Configuration**:
   - Training and validation file lists
   - Audio preprocessing parameters
   - Sampling rate

For detailed configuration options, refer to the example configuration files in the `configs` directory.

Sources: [README.md:99-106]()

## Monitoring and Logging

During training, Vocos logs various metrics and artifacts:

1. **Loss Values**:
   - Discriminator losses
   - Generator adversarial losses
   - Feature matching losses
   - Mel-spectrogram loss

2. **Audio Samples** (every 1000 steps):
   - Original input audio
   - Generated audio

3. **Spectrograms**:
   - Original mel-spectrograms
   - Generated mel-spectrograms

4. **Validation Metrics**:
   - Mel loss
   - UTMOS score (if enabled)
   - PESQ score (if enabled)
   - Periodicity metrics (if enabled)

Sources: [vocos/experiment.py:165-186](), [vocos/experiment.py:242-279]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/vocos-encodec.yaml](configs/vocos-encodec.yaml)
- [configs/vocos-imdct.yaml](configs/vocos-imdct.yaml)
- [configs/vocos-resnet.yaml](configs/vocos-resnet.yaml)
- [configs/vocos.yaml](configs/vocos.yaml)

</details>



This page explains how to configure the training process for Vocos neural vocoder models. The Vocos system uses PyTorch Lightning for training management and provides a flexible configuration system based on YAML files. For information about the actual training pipeline implementation, see [Training Pipeline](#4), and for loss functions used during training, see [Loss Functions](#4.2).

## Overview of Configuration System

Vocos uses a hierarchical YAML-based configuration that defines all aspects of model training:

```mermaid
flowchart TD
    config["Configuration File (.yaml)"] --> data["Data Configuration"]
    config --> model["Model Configuration"]
    config --> trainer["Trainer Configuration"]
    
    data --> datamodule["VocosDataModule"]
    data --> train_params["Training Data Parameters"]
    data --> val_params["Validation Data Parameters"]
    
    model --> exp_class["Experiment Class"]
    model --> feature_extractors["Feature Extractor Config"]
    model --> backbone["Backbone Config"]
    model --> head["Head Config"]
    model --> hyperparams["Training Hyperparameters"]
    
    trainer --> logger["Logger Config"]
    trainer --> callbacks["Callbacks"]
    trainer --> resources["Hardware Resources"]
    trainer --> limits["Training Limits"]
```

Sources: [configs/vocos.yaml](), [configs/vocos-encodec.yaml](), [configs/vocos-resnet.yaml](), [configs/vocos-imdct.yaml]()

## Configuration Types

Vocos provides several pre-defined configuration templates that you can use as a starting point:

| Configuration File | Description | Primary Use Case |
|-------------------|-------------|-----------------|
| `vocos.yaml` | Standard configuration with mel-spectrogram features and ISTFT head | General-purpose high-quality vocoding |
| `vocos-encodec.yaml` | Configuration for EnCodec token-based vocoding | Integration with EnCodec-based models (e.g., Bark) |
| `vocos-imdct.yaml` | Configuration using IMDCT-based reconstruction head | Alternative to ISTFT-based reconstruction |
| `vocos-resnet.yaml` | Configuration using ResNet backbone | Alternate architecture with potentially different quality/efficiency tradeoffs |

Sources: [configs/vocos.yaml](), [configs/vocos-encodec.yaml](), [configs/vocos-resnet.yaml](), [configs/vocos-imdct.yaml]()

## Data Configuration

The data section configures the dataset handling through the `VocosDataModule`:

```mermaid
classDiagram
    class VocosDataModule {
        train_params
        val_params
        setup()
        train_dataloader()
        val_dataloader()
    }
    
    class DataParameters {
        filelist_path: str
        sampling_rate: int
        num_samples: int
        batch_size: int
        num_workers: int
    }
    
    VocosDataModule -- DataParameters : uses
```

Key data configuration parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `filelist_path` | Path to a file listing audio files for training/validation | User-specific (marked as `???` in templates) |
| `sampling_rate` | Audio sampling rate in Hz | 24000 |
| `num_samples` | Number of audio samples per training example | 16384 (standard), 24000 (encodec) |
| `batch_size` | Number of examples per batch | 16 |
| `num_workers` | Number of data loading worker processes | 8 |

Sources: [configs/vocos.yaml:4-19](), [configs/vocos-encodec.yaml:4-19]()

## Model Configuration

The model section defines the neural vocoder architecture and training parameters:

```mermaid
flowchart LR
    subgraph "Model Configuration"
        direction TB
        exp_class["Experiment Class<br>VocosExp or VocosEncodecExp"]
        
        subgraph "Components"
            direction TB
            feature_ext["Feature Extractor<br>MelSpectrogramFeatures or EncodecFeatures"]
            backbone["Backbone<br>VocosBackbone or VocosResNetBackbone"]
            head["Head<br>ISTFTHead or IMDCTCosHead"]
        end
        
        subgraph "Hyperparameters"
            direction TB
            lr["initial_learning_rate"]
            loss_coeffs["mel_loss_coeff<br>mrd_loss_coeff"]
            warmup["num_warmup_steps"]
            pretrain["pretrain_mel_steps"]
        end
        
        subgraph "Evaluation"
            direction TB
            metrics["evaluate_utmos<br>evaluate_pesq<br>evaluate_periodicty"]
        end
    end
    
    exp_class --> Components
    exp_class --> Hyperparameters
    exp_class --> Evaluation
```

Sources: [configs/vocos.yaml:21-59](), [configs/vocos-encodec.yaml:21-58](), [configs/vocos-imdct.yaml:21-58](), [configs/vocos-resnet.yaml:21-58]()

### Experiment Class

The first choice to make is which experiment class to use:

| Experiment Class | Use Case | Configuration File |
|------------------|----------|-------------------|
| `VocosExp` | Standard vocoder training with mel-spectrogram input | `vocos.yaml`, `vocos-resnet.yaml`, `vocos-imdct.yaml` |
| `VocosEncodecExp` | Training with EnCodec token input | `vocos-encodec.yaml` |

Sources: [configs/vocos.yaml:22](), [configs/vocos-encodec.yaml:22]()

### Feature Extractors

The feature extractor determines what type of input features the model will use:

| Feature Extractor | Parameters | Configuration |
|-------------------|------------|---------------|
| `MelSpectrogramFeatures` | `sample_rate`, `n_fft`, `hop_length`, `n_mels`, `padding` | `vocos.yaml`, `vocos-resnet.yaml`, `vocos-imdct.yaml` |
| `EncodecFeatures` | `encodec_model`, `bandwidths`, `train_codebooks` | `vocos-encodec.yaml` |

For mel-spectrogram features, typical parameters are:
```yaml
sample_rate: 24000
n_fft: 1024
hop_length: 256
n_mels: 100
padding: center
```

For EnCodec features, typical parameters are:
```yaml
encodec_model: encodec_24khz
bandwidths: [1.5, 3.0, 6.0, 12.0]
train_codebooks: false
```

Sources: [configs/vocos.yaml:36-43](), [configs/vocos-encodec.yaml:36-41]()

### Backbone Models

The backbone network processes the input features:

| Backbone Model | Key Parameters | Configuration |
|----------------|----------------|---------------|
| `VocosBackbone` | `input_channels`, `dim`, `intermediate_dim`, `num_layers`, `adanorm_num_embeddings` (optional) | `vocos.yaml`, `vocos-encodec.yaml`, `vocos-imdct.yaml` |
| `VocosResNetBackbone` | `input_channels`, `dim`, `num_blocks` | `vocos-resnet.yaml` |

For the standard `VocosBackbone`, typical parameters are:
```yaml
input_channels: 100  # Should match n_mels for mel input
dim: 512             # Model dimension
intermediate_dim: 1536
num_layers: 8
```

For EnCodec-based models, the additional parameter:
```yaml
adanorm_num_embeddings: 4  # Number of bandwidth conditions
```

Sources: [configs/vocos.yaml:45-51](), [configs/vocos-encodec.yaml:43-50](), [configs/vocos-resnet.yaml:45-50]()

### Fourier Heads

The head component determines how spectral coefficients are converted to audio:

| Head | Key Parameters | Configuration |
|------|----------------|---------------|
| `ISTFTHead` | `dim`, `n_fft`, `hop_length`, `padding` | `vocos.yaml`, `vocos-encodec.yaml`, `vocos-resnet.yaml` |
| `IMDCTCosHead` | `dim`, `mdct_frame_len`, `padding` | `vocos-imdct.yaml` |

For ISTFT head, typical parameters are:
```yaml
dim: 512           # Should match backbone dim
n_fft: 1024
hop_length: 256
padding: center
```

For IMDCT head, typical parameters are:
```yaml
dim: 512
mdct_frame_len: 512  # Usually mel-spec hop_length * 2
padding: center
```

Sources: [configs/vocos.yaml:53-59](), [configs/vocos-encodec.yaml:52-58](), [configs/vocos-imdct.yaml:53-58]()

### Training Hyperparameters

Key training hyperparameters include:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `initial_learning_rate` | Starting learning rate | 5e-4 |
| `mel_loss_coeff` | Weight for mel-spectrogram reconstruction loss | 45 |
| `mrd_loss_coeff` | Weight for multi-resolution discriminator loss | 0.1 or 1.0 |
| `num_warmup_steps` | Number of optimizer warmup steps | 0 |
| `pretrain_mel_steps` | Number of steps to pretrain with only mel loss before GAN training | 0 |

The `mrd_loss_coeff` is typically higher (1.0) for EnCodec models compared to mel-spectrogram models (0.1).

Sources: [configs/vocos.yaml:24-29](), [configs/vocos-encodec.yaml:24-29]()

### Evaluation Configuration

Vocos can automatically evaluate generated audio with these metrics:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `evaluate_utmos` | Evaluate using UTMOS perceptual quality metric | true |
| `evaluate_pesq` | Evaluate using PESQ metric | true |
| `evaluate_periodicty` | Evaluate using periodicity analysis | true |

Sources: [configs/vocos.yaml:31-34](), [configs/vocos-encodec.yaml:31-34]()

## Trainer Configuration

The trainer section configures PyTorch Lightning's training process:

```mermaid
flowchart TD
    subgraph "Trainer Configuration"
        logger["TensorBoardLogger"]
        
        subgraph "Callbacks"
            lr_monitor["LearningRateMonitor"]
            model_summary["ModelSummary"]
            checkpoint["ModelCheckpoint"]
            grad_norm["GradNormCallback"]
        end
        
        subgraph "Training Parameters"
            max_steps["max_steps: 2000000"]
            val_batches["limit_val_batches: 100"]
            log_freq["log_every_n_steps: 100"]
        end
        
        subgraph "Hardware"
            accelerator["accelerator: gpu"]
            strategy["strategy: ddp"]
            devices["devices: [0]"]
        end
    end
```

Sources: [configs/vocos.yaml:61-87](), [configs/vocos-encodec.yaml:60-86]()

### Logger and Callbacks

Vocos uses TensorBoard for logging and several callbacks:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `TensorBoardLogger` | Records metrics, audio samples, and other training data | `save_dir: logs/` |
| `LearningRateMonitor` | Tracks learning rate changes | - |
| `ModelSummary` | Displays model architecture summary | `max_depth: 2` |
| `ModelCheckpoint` | Saves model checkpoints | `monitor: val_loss`, `save_top_k: 3`, `save_last: true` |
| `GradNormCallback` | Monitors gradient norms | - |

Sources: [configs/vocos.yaml:61-76](), [configs/vocos-encodec.yaml:60-76]()

### Training Limits

Important training limits and settings:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `max_steps` | Maximum number of optimizer steps | 2000000 |
| `limit_val_batches` | Number of validation batches to process | 100 |
| `log_every_n_steps` | Logging frequency | 100 |

Note: The `max_steps` value (2M) includes both generator and discriminator steps, equivalent to 1M generator updates.

Sources: [configs/vocos.yaml:78-87](), [configs/vocos-encodec.yaml:78-86]()

### Hardware Configuration

Hardware resources are configured with:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `accelerator` | Hardware accelerator type | gpu |
| `strategy` | Training strategy | ddp (Distributed Data Parallel) |
| `devices` | GPU devices to use | [0] (single GPU) |

Sources: [configs/vocos.yaml:83-85](), [configs/vocos-encodec.yaml:83-85]()

## Configuration Selection Guide

The following diagram helps select the appropriate configuration based on your use case:

```mermaid
flowchart TD
    start["Select Configuration"] --> input_type{"What input type?"}
    
    input_type -->|"Mel-spectrogram"| backbone_choice{"Choose backbone"}
    input_type -->|"EnCodec tokens"| encodec["Use vocos-encodec.yaml<br>with VocosEncodecExp"]
    
    backbone_choice -->|"ConvNeXt (Default)"| transform{"Choose transform method"}
    backbone_choice -->|"ResNet"| resnet["Use vocos-resnet.yaml<br>with VocosResNetBackbone"]
    
    transform -->|"ISTFT (Default)"| standard["Use vocos.yaml<br>with ISTFTHead"]
    transform -->|"IMDCT"| imdct["Use vocos-imdct.yaml<br>with IMDCTCosHead"]
```

Sources: [configs/vocos.yaml](), [configs/vocos-encodec.yaml](), [configs/vocos-resnet.yaml](), [configs/vocos-imdct.yaml]()

## Customizing Configuration

To create a custom configuration:

1. Start with the closest template config file
2. Modify the data paths to point to your dataset
3. Adjust model hyperparameters as needed
4. Configure hardware resources based on your system
5. Run training with:
   ```
   python -m vocos.train --config path/to/your/config.yaml
   ```

You can override any configuration value from the command line:
```
python -m vocos.train --config configs/vocos.yaml data.train_params.filelist_path=/path/to/train.txt
```

Sources: [configs/vocos.yaml](), [configs/vocos-encodec.yaml](), [configs/vocos-resnet.yaml](), [configs/vocos-imdct.yaml]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vocos/experiment.py](vocos/experiment.py)
- [vocos/loss.py](vocos/loss.py)

</details>



This page details the loss functions used to train the Vocos neural vocoder. Loss functions play a critical role in guiding the model to generate high-quality audio that closely matches the characteristics of natural speech. For information about the overall training configuration, see [Training Configuration](#4.1), and for evaluation of model quality, see [Evaluation Metrics](#4.3).

## Loss Function Overview

Vocos employs a combination of reconstruction and adversarial losses, following a GAN-based training approach. These loss functions work together to ensure both spectral accuracy and perceptual audio quality.

```mermaid
flowchart TD
    subgraph "Vocos Loss Functions"
        TotalLoss["Total Loss"]
        
        MelLoss["MelSpecReconstructionLoss"]
        AdvLoss["Adversarial Losses"]
        
        GenLoss["GeneratorLoss"]
        DiscLoss["DiscriminatorLoss"]
        FMLoss["FeatureMatchingLoss"]
        
        TotalLoss --> MelLoss
        TotalLoss --> AdvLoss
        
        AdvLoss --> GenLoss
        AdvLoss --> DiscLoss
        AdvLoss --> FMLoss
    end
    
    Audio["Generated Audio"] --> MelLoss
    Audio --> GenLoss
    Audio --> FMLoss
    
    GTAudio["Ground Truth Audio"] --> MelLoss
    GTAudio --> DiscLoss
    GTAudio --> FMLoss
    
    classDef primary fill:#eee,stroke:#333,stroke-width:2px;
    class TotalLoss,MelLoss,AdvLoss primary;
```

Sources: [vocos/loss.py:1-114](), [vocos/experiment.py:63-65]()

## Core Loss Components

Vocos uses four main loss components that are defined in the `vocos/loss.py` file:

### 1. Mel-Spectrogram Reconstruction Loss

The Mel-Spectrogram Reconstruction Loss calculates the L1 distance between the mel-scaled magnitude spectrograms of the ground truth audio and the generated audio. This loss ensures spectral accuracy in the frequency domain.

```mermaid
flowchart LR
    YHat["Generated Audio<br>(y_hat)"] --> MelSpec1["MelSpectrogram"]
    Y["Ground Truth Audio<br>(y)"] --> MelSpec2["MelSpectrogram"]
    
    MelSpec1 --> SafeLog1["Safe Log"]
    MelSpec2 --> SafeLog2["Safe Log"]
    
    SafeLog1 --> L1Loss["L1 Loss"]
    SafeLog2 --> L1Loss
    
    L1Loss --> MelLoss["MelSpecReconstructionLoss"]
```

Sources: [vocos/loss.py:10-37]()

**Implementation Details:**
- Uses `torchaudio.transforms.MelSpectrogram` to compute mel-spectrograms
- Default parameters: n_fft=1024, hop_length=256, n_mels=100
- Applies safe logarithm to avoid numerical issues with very small values
- Computes L1 (mean absolute error) loss between the log-mel spectrograms

### 2. Generator Loss

The Generator Loss is an adversarial loss that encourages the generator to produce audio that can fool the discriminator. It is calculated from the discriminator's outputs for generated samples.

```python
l = torch.mean(torch.clamp(1 - dg, min=0))
```

Where `dg` is the discriminator output for generated audio. The loss is higher when the discriminator successfully identifies the audio as generated (low `dg` values).

Sources: [vocos/loss.py:40-62]()

### 3. Discriminator Loss

The Discriminator Loss helps the discriminator distinguish between real and generated audio. It consists of two components:

```python
r_loss = torch.mean(torch.clamp(1 - dr, min=0))  # Loss for real samples
g_loss = torch.mean(torch.clamp(1 + dg, min=0))  # Loss for generated samples
```

Where `dr` is the discriminator output for real audio and `dg` is the output for generated audio. The discriminator is trained to assign high values to real audio and low values to generated audio.

Sources: [vocos/loss.py:64-93]()

### 4. Feature Matching Loss

The Feature Matching Loss compares the feature maps extracted by the discriminator for real and generated audio. This loss encourages structural similarity in the hidden representations, beyond just matching the final discriminator output.

```python
loss += torch.mean(torch.abs(rl - gl))
```

Where `rl` and `gl` are feature maps from the discriminator for real and generated audio, respectively.

Sources: [vocos/loss.py:95-114]()

## Loss Calculation in Training

The VocosExp class combines these losses during training with configurable coefficients:

```mermaid
flowchart TD
    subgraph "Generator Training Step"
        AudioHat["Generated Audio"] --> MelLoss["MelSpecReconstructionLoss"]
        AudioHat --> MPDisc["MultiPeriodDiscriminator"]
        AudioHat --> MRDisc["MultiResolutionDiscriminator"]
        
        AudioInput["Ground Truth Audio"] --> MelLoss
        AudioInput --> MPDisc
        AudioInput --> MRDisc
        
        MPDisc --> GenLossMP["GeneratorLoss (MP)"]
        MPDisc --> FMLossMP["FeatureMatchingLoss (MP)"]
        
        MRDisc --> GenLossMRD["GeneratorLoss (MRD)"]
        MRDisc --> FMLossMRD["FeatureMatchingLoss (MRD)"]
        
        GenLossMP --> TotalLoss["Total Generator Loss"]
        GenLossMRD --"* mrd_loss_coeff"--> TotalLoss
        FMLossMP --> TotalLoss
        FMLossMRD --"* mrd_loss_coeff"--> TotalLoss
        MelLoss --"* mel_loss_coeff"--> TotalLoss
    end
```

Sources: [vocos/experiment.py:130-163]()

## Loss Coefficients and Training Phases

Vocos employs a phased training approach with configurable loss coefficients:

1. **Pre-training Phase**: Initially, only the Mel-Spectrogram Reconstruction Loss is used to pre-train the model for a specified number of steps (`pretrain_mel_steps`).

2. **GAN Training Phase**: After pre-training, adversarial losses are introduced to improve perceptual quality.

The balance between these losses is controlled by two main coefficients:
- `mel_loss_coeff`: Controls the weight of the Mel-Spectrogram Reconstruction Loss (default: 45)
- `mrd_loss_coeff`: Controls the weight of the Multi-Resolution Discriminator losses (default: 1.0)

Additionally, Vocos supports an optional decay of the mel loss coefficient over time with the `decay_mel_coeff` parameter, which gradually reduces the influence of spectral matching in favor of the adversarial losses.

```mermaid
gantt
    title "Vocos Training Phases"
    dateFormat X
    axisFormat %s
    
    section "Loss Components"
    Mel-Spectrogram Loss (Only)      :done, mel1, 0, pretrain_mel_steps
    Mel-Spectrogram Loss             :mel2, after mel1, 1000
    Adversarial Losses               :adv, after mel1, 1000
    Feature Matching Loss            :fm, after mel1, 1000
    
    section "Mel Loss Coefficient"
    Full Coefficient                  :coef1, 0, 500
    Decaying Coefficient (optional)   :coef2, after coef1, 500
```

Sources: [vocos/experiment.py:288-305]()

## Loss Functions and Discriminators

The adversarial losses depend on two types of discriminators:

1. **MultiPeriodDiscriminator**: Analyzes the audio at different periodic patterns
2. **MultiResolutionDiscriminator**: Analyzes the audio at different temporal resolutions

These discriminators provide feedback for both the Generator and Discriminator losses, as well as feature maps for the Feature Matching Loss.

```mermaid
flowchart LR
    subgraph "Input"
        AudioHat["Generated Audio"]
        AudioGT["Ground Truth Audio"]
    end
    
    subgraph "Discriminators"
        MPD["MultiPeriodDiscriminator"]
        MRD["MultiResolutionDiscriminator"]
    end
    
    subgraph "Outputs"
        RealScoreMP["Real Scores (MP)"]
        GenScoreMP["Generated Scores (MP)"]
        FeatureMapsRMP["Feature Maps Real (MP)"]
        FeatureMapsGMP["Feature Maps Gen (MP)"]
        
        RealScoreMRD["Real Scores (MRD)"]
        GenScoreMRD["Generated Scores (MRD)"]
        FeatureMapsRMRD["Feature Maps Real (MRD)"]
        FeatureMapsGMRD["Feature Maps Gen (MRD)"]
    end
    
    subgraph "Losses"
        DLossMP["DiscriminatorLoss (MP)"]
        GLossMP["GeneratorLoss (MP)"]
        FMLossMP["FeatureMatchingLoss (MP)"]
        
        DLossMRD["DiscriminatorLoss (MRD)"]
        GLossMRD["GeneratorLoss (MRD)"]
        FMLossMRD["FeatureMatchingLoss (MRD)"]
    end
    
    AudioHat --> MPD
    AudioGT --> MPD
    AudioHat --> MRD
    AudioGT --> MRD
    
    MPD --> RealScoreMP
    MPD --> GenScoreMP
    MPD --> FeatureMapsRMP
    MPD --> FeatureMapsGMP
    
    MRD --> RealScoreMRD
    MRD --> GenScoreMRD
    MRD --> FeatureMapsRMRD
    MRD --> FeatureMapsGMRD
    
    RealScoreMP --> DLossMP
    GenScoreMP --> DLossMP
    GenScoreMP --> GLossMP
    FeatureMapsRMP --> FMLossMP
    FeatureMapsGMP --> FMLossMP
    
    RealScoreMRD --> DLossMRD
    GenScoreMRD --> DLossMRD
    GenScoreMRD --> GLossMRD
    FeatureMapsRMRD --> FMLossMRD
    FeatureMapsGMRD --> FMLossMRD
```

Sources: [vocos/experiment.py:59-65](), [vocos/experiment.py:107-122](), [vocos/experiment.py:132-143]()

## Conditional GAN Losses in VocosEncodecExp

For the EnCodec-based model (VocosEncodecExp), the losses work similarly but with an additional conditioning on bandwidth ID:

```mermaid
flowchart TD
    subgraph "VocosEncodecExp Training"
        RandomBW["Random bandwidth_id<br>during training"]
        FixedBW["Fixed bandwidth_id=0<br>during validation"]
        
        RandomBW --> TrainingStep["training_step()"]
        FixedBW --> ValidationStep["validation_step()"]
        
        TrainingStep --> MultiPeriodDiscWithEmbed["MultiPeriodDiscriminator<br>with num_embeddings"]
        TrainingStep --> MultiResDiscWithEmbed["MultiResolutionDiscriminator<br>with num_embeddings"]
        
        MultiPeriodDiscWithEmbed --> LossFunctions["Standard Loss Functions<br>conditioned on bandwidth_id"]
        MultiResDiscWithEmbed --> LossFunctions
    end
```

Sources: [vocos/experiment.py:308-371]()

## Summary of Loss Function Parameters

| Loss Function | Default Parameters | Purpose |
|---------------|-------------------|---------|
| MelSpecReconstructionLoss | sample_rate=24000<br>n_fft=1024<br>hop_length=256<br>n_mels=100 | Ensures spectral accuracy |
| GeneratorLoss | - | Encourages generator to fool discriminator |
| DiscriminatorLoss | - | Helps discriminator distinguish real from generated |
| FeatureMatchingLoss | - | Encourages similarity in feature space |

The combination of these losses, weighted appropriately through training phases, enables Vocos to generate high-quality audio that balances spectral accuracy with perceptual quality.

Sources: [vocos/loss.py:1-114](), [vocos/experiment.py:18-67]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metrics/UTMOS.py](metrics/UTMOS.py)
- [metrics/periodicity.py](metrics/periodicity.py)
- [requirements-train.txt](requirements-train.txt)
- [vocos/experiment.py](vocos/experiment.py)

</details>



This page describes the metrics used to evaluate the quality of audio generated by the Vocos neural vocoder system. These metrics provide objective measurements of various aspects of audio quality during model validation and testing. For information about the training process and loss functions, see [Loss Functions](#4.2).

## Overview

Vocos employs multiple complementary evaluation metrics to assess different aspects of synthesized audio quality:

1. **UTMOS Score** - An automatic Mean Opinion Score predictor that estimates subjective audio quality
2. **PESQ Score** - Perceptual Evaluation of Speech Quality, a standardized metric for voice quality
3. **Periodicity Metrics** - Metrics that evaluate how well the model preserves pitch and periodicity characteristics
4. **Mel-Spectrogram Loss** - Measures spectral reconstruction accuracy

These metrics work together to provide a comprehensive assessment of the model's performance in generating high-quality audio.

Sources: [vocos/experiment.py:197-240](), [metrics/UTMOS.py](), [metrics/periodicity.py]()

## Evaluation Pipeline

During validation, Vocos processes audio through the following evaluation pipeline:

```mermaid
flowchart TD
    subgraph "Input Audio"
        GT["Ground Truth Audio"] 
        GEN["Generated Audio"]
    end
    
    subgraph "Preprocessing"
        Resample["Resample to 16kHz"]
    end
    
    subgraph "Metrics Calculation"
        UTMOS["UTMOSScore.score()"]
        PESQ["pesq()"]
        Periodicity["calculate_periodicity_metrics()"]
        MelLoss["melspec_loss()"]
    end
    
    GT --> Resample
    GEN --> Resample
    
    Resample -->|"audio_16_khz"| PESQ
    Resample -->|"audio_16_khz"| UTMOS
    Resample -->|"audio_16_khz"| Periodicity
    
    GT -->|"original audio"| MelLoss
    GEN -->|"synthesized audio"| MelLoss
    
    UTMOS --> TotalLoss["Total Validation Loss"]
    PESQ --> TotalLoss
    Periodicity --> MetricsOutput["Periodicity Metrics:<br>- periodicity_loss<br>- pitch_loss<br>- f1_score"]
    MelLoss --> TotalLoss
    
    MetricsOutput --> Logging["Metric Logging"]
    TotalLoss --> Logging
```

In the `validation_step` method of the `VocosExp` class, both ground truth and generated audio are processed through this pipeline. The audio is first resampled to 16kHz for UTMOS, PESQ, and periodicity calculations. The results are combined into a total validation loss and individually logged for monitoring.

Sources: [vocos/experiment.py:197-240]()

## Detailed Metrics

### UTMOS Score

UTMOS (University of Tokyo Mean Opinion Score) is an automatic MOS predictor that estimates the subjective quality of speech audio. It outputs a score on a scale from 1 to 5, with higher scores indicating better quality.

```mermaid
flowchart LR
    AudioInput["Audio Waveform"] --> UTMOSModel["UTMOSScore Model"]
    UTMOSModel --> SSLModel["SSL Model<br>(wav2vec_small)"]
    UTMOSModel --> DomainEmb["Domain Embedding"]
    SSLModel --> SSLFeatures["SSL Features"]
    DomainEmb --> DomainFeatures["Domain Features"]
    SSLFeatures --> LDConditioner["LD Conditioner<br>(LSTM Network)"]
    DomainFeatures --> LDConditioner
    LDConditioner --> Projection["Projection Layer"]
    Projection --> Score["UTMOS Score<br>(1-5 scale)"]
```

The UTMOS implementation in Vocos:
- Uses a pre-trained wav2vec small model for feature extraction
- Processes audio through an LSTM-based conditioner network
- Produces a score that correlates well with human perception of audio quality

Sources: [metrics/UTMOS.py:19-53]()

### PESQ Score

PESQ (Perceptual Evaluation of Speech Quality) is a standardized ITU-T metric for assessing voice quality. It measures the degradation between a reference signal and a processed signal.

```mermaid
flowchart LR
    RefAudio["Reference Audio<br>(16kHz)"] --> PESQAlgorithm["PESQ Algorithm"]
    DegAudio["Degraded Audio<br>(16kHz)"] --> PESQAlgorithm
    PESQAlgorithm --> ScoreOutput["PESQ Score<br>(1-5 scale)"]
```

In Vocos:
- The wideband PESQ mode ("wb") is used, which operates on 16kHz audio
- Scores range from 1 to 5, with higher values indicating better quality
- PESQ is particularly sensitive to distortions that affect speech intelligibility

Sources: [vocos/experiment.py:216-225]()

### Periodicity Metrics

Periodicity metrics evaluate how well the model preserves the pitch and periodicity characteristics of speech. These metrics are important for assessing the naturalness of synthesized speech.

```mermaid
flowchart TD
    GTAudio["Ground Truth Audio"] --> TorchCREPE1["predict_pitch()<br>using TorchCREPE"]
    GenAudio["Generated Audio"] --> TorchCREPE2["predict_pitch()<br>using TorchCREPE"]
    
    TorchCREPE1 --> GTrueP["True Pitch"]
    TorchCREPE1 --> GTruePerio["True Periodicity"]
    TorchCREPE2 --> PredP["Predicted Pitch"]
    TorchCREPE2 --> PredPerio["Predicted Periodicity"]
    
    GTrueP --> VoicedClassify["Voiced Frames<br>Classification"]
    PredP --> VoicedClassify
    
    GTruePerio --> PeriodicityLoss["Periodicity Loss<br>(RMSE)"]
    PredPerio --> PeriodicityLoss
    
    GTrueP --> PitchLoss["Pitch Loss<br>(cents RMSE)"]
    PredP --> PitchLoss
    
    VoicedClassify --> F1Score["Voice/Unvoice<br>F1 Score"]
```

The periodicity metrics in Vocos include:

1. **Periodicity Loss**: RMSE between the predicted and true periodicity values
2. **Pitch Loss**: RMSE of pitch differences in cents between voiced frames
3. **F1 Score**: Accuracy of voiced/unvoiced frame classification

These metrics are implemented using TorchCREPE, a PyTorch implementation of CREPE (Convolutional Representation for Pitch Estimation).

Sources: [metrics/periodicity.py:16-105](), [vocos/experiment.py:204-209]()

### Mel-Spectrogram Loss

The mel-spectrogram loss measures the spectral difference between the ground truth and synthesized audio using the L1 distance between their mel-spectrograms.

```mermaid
flowchart LR
    GTAudio["Ground Truth Audio"] --> MelSpec1["Mel-Spectrogram<br>Extraction"]
    GenAudio["Generated Audio"] --> MelSpec2["Mel-Spectrogram<br>Extraction"]
    
    MelSpec1 --> GTMel["Ground Truth<br>Mel-Spectrogram"]
    MelSpec2 --> GenMel["Generated<br>Mel-Spectrogram"]
    
    GTMel --> L1Loss["L1 Loss Calculation"]
    GenMel --> L1Loss
    
    L1Loss --> MelLossOutput["Mel-Spectrogram<br>Loss"]
```

The mel-spectrogram loss:
- Is the same loss used during training
- Ensures spectral accuracy of the generated audio
- Provides a direct measure of reconstruction fidelity

Sources: [vocos/experiment.py:227]()

## Metrics Configuration

The evaluation metrics can be enabled or disabled in the `VocosExp` class initialization parameters:

```python
def __init__(
    self,
    # ... other parameters
    evaluate_utmos: bool = False,
    evaluate_pesq: bool = False,
    evaluate_periodicty: bool = False,
):
```

By default, the compute-intensive metrics (UTMOS, PESQ, and periodicity) are disabled to speed up validation during training. They can be enabled when more comprehensive evaluation is needed.

Sources: [vocos/experiment.py:20-36]()

## Metric Integration with Training

The evaluation metrics are integrated into the PyTorch Lightning training loop through:

1. **Validation Step**: Each batch is processed to calculate all enabled metrics
2. **Validation Epoch End**: Results are aggregated across all batches
3. **Logging**: Metrics are logged to the experiment tracker (e.g., TensorBoard)
4. **Visualization**: Audio samples and mel-spectrograms are logged periodically

This allows for monitoring the model's performance across different quality dimensions throughout the training process.

Sources: [vocos/experiment.py:242-279]()

## Summary

The following table summarizes the evaluation metrics used in Vocos:

| Metric | What It Measures | Scale | Implementation | Dependencies |
|--------|------------------|-------|----------------|--------------|
| UTMOS Score | Subjective perceptual quality | 1-5 (higher is better) | `UTMOSScore` class | fairseq, wav2vec_small.pt |
| PESQ Score | Speech quality degradation | 1-5 (higher is better) | `pesq` package | pesq |
| Periodicity Loss | Periodicity accuracy | RMSE (lower is better) | `calculate_periodicity_metrics()` | torchcrepe |
| Pitch Loss | Pitch accuracy | Cents RMSE (lower is better) | `calculate_periodicity_metrics()` | torchcrepe |
| F1 Score | Voiced/unvoiced classification | 0-1 (higher is better) | `calculate_periodicity_metrics()` | torchcrepe |
| Mel Loss | Spectral reconstruction | L1 loss (lower is better) | `MelSpecReconstructionLoss` class | torchaudio |

These metrics collectively provide a comprehensive assessment of the Vocos model's ability to generate high-quality, natural-sounding audio from various input representations.

Sources: [vocos/experiment.py:197-240](), [metrics/UTMOS.py](), [metrics/periodicity.py](), [requirements-train.txt]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/experiment.py](vocos/experiment.py)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This document covers advanced usage and customization of the Vocos neural vocoder system. It is aimed at users who want to go beyond the basic usage patterns and create custom models or implement conditional generation. For basic usage with pre-trained models, refer to [Using Pre-trained Models](#3).

## Custom Model Creation

Vocos provides flexibility for creating custom neural vocoder models tailored to specific requirements. This section covers how to build custom Vocos models from scratch and modify individual components.

### Understanding the Vocos Architecture

Before creating custom models, it's important to understand the modular architecture of Vocos.

```mermaid
flowchart TD
    subgraph "Vocos Core Components"
        FE["FeatureExtractor"]
        BB["Backbone"]
        H["FourierHead"]
        V["Vocos Class"] --> FE
        V --> BB
        V --> H
    end
    
    subgraph "CustomizableFeatureExtractors"
        FE --> MSF["MelSpectrogramFeatures"]
        FE --> EF["EncodecFeatures"]
        FE --> CF["CustomFeatureExtractor"]
    end
    
    subgraph "CustomizableBackbones"
        BB --> VB["VocosBackbone<br>(ConvNeXt blocks)"]
        BB --> VRNB["VocosResNetBackbone<br>(ResNet blocks)"]
        BB --> CB["CustomBackbone"]
    end
    
    subgraph "CustomizableFourierHeads"
        H --> ISTFT["ISTFTHead"]
        H --> IMDCTS["IMDCTSymExpHead"]
        H --> IMDCTC["IMDCTCosHead"]
        H --> CH["CustomHead"]
    end
```

Sources: [vocos/pretrained.py:33-60]()

### Creating a Custom Vocos Model

There are two primary ways to create custom Vocos models:

#### 1. Using the Vocos Constructor

You can directly instantiate a Vocos model by providing custom implementations of the three core components:

```python
from vocos import Vocos
from vocos.feature_extractors import MelSpectrogramFeatures
from vocos.models import VocosBackbone
from vocos.heads import ISTFTHead

# Create custom components
feature_extractor = MelSpectrogramFeatures(
    sample_rate=24000,
    n_fft=1024,
    hop_length=256,
    n_mels=100
)

backbone = VocosBackbone(
    input_channels=100,
    hidden_channels=512,
    depth=4
)

head = ISTFTHead(
    hidden_channels=512,
    hop_length=256
)

# Instantiate the model
custom_vocos = Vocos(
    feature_extractor=feature_extractor,
    backbone=backbone,
    head=head
)
```

Sources: [vocos/pretrained.py:41-45]()

#### 2. Using the from_hparams Method

For more complex configurations, you can define your model in a YAML configuration file and load it using the `from_hparams` method:

```python
from vocos import Vocos

# Load from configuration file
custom_vocos = Vocos.from_hparams("path/to/config.yaml")
```

The YAML configuration should define the feature extractor, backbone, and head components:

```yaml
feature_extractor:
  class_path: vocos.feature_extractors.MelSpectrogramFeatures
  init_args:
    sample_rate: 24000
    n_fft: 1024
    hop_length: 256
    n_mels: 100

backbone:
  class_path: vocos.models.VocosBackbone
  init_args:
    input_channels: 100
    hidden_channels: 512
    depth: 4

head:
  class_path: vocos.heads.ISTFTHead
  init_args:
    hidden_channels: 512
    hop_length: 256
```

Sources: [vocos/pretrained.py:49-60]()

### Customizing Individual Components

Vocos allows for customization of each of its three main components:

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +forward(audio_input)
    }
    
    class Backbone {
        <<abstract>>
        +forward(features)
    }
    
    class FourierHead {
        <<abstract>>
        +forward(x)
    }
    
    class MelSpectrogramFeatures {
        +mel_spec
        +forward(audio_input)
    }
    
    class EncodecFeatures {
        +encodec
        +codebook_weights
        +bandwidths
        +forward(audio_input, bandwidth_id)
    }
    
    class VocosBackbone {
        +input_proj
        +layers
        +forward(features, bandwidth_id?)
    }
    
    class VocosResNetBackbone {
        +input_proj
        +blocks
        +forward(features)
    }
    
    class ISTFTHead {
        +proj
        +forward(x)
    }
    
    class IMDCTSymExpHead {
        +proj
        +forward(x)
    }
    
    FeatureExtractor <|-- MelSpectrogramFeatures
    FeatureExtractor <|-- EncodecFeatures
    Backbone <|-- VocosBackbone
    Backbone <|-- VocosResNetBackbone
    FourierHead <|-- ISTFTHead
    FourierHead <|-- IMDCTSymExpHead
    
    class CustomFeatureExtractor {
        +forward(audio_input)
    }
    
    class CustomBackbone {
        +forward(features)
    }
    
    class CustomHead {
        +forward(x)
    }
    
    FeatureExtractor <|-- CustomFeatureExtractor
    Backbone <|-- CustomBackbone
    FourierHead <|-- CustomHead
```

To create custom components, you need to extend the base classes and implement the required methods:

1. **Custom Feature Extractor**: Extend `FeatureExtractor` and implement the `forward` method
2. **Custom Backbone**: Extend `Backbone` and implement the `forward` method
3. **Custom Head**: Extend `FourierHead` and implement the `forward` method

Sources: [vocos/pretrained.py:33-45]()

## Conditional Generation

Vocos supports conditional generation, particularly with EnCodec, allowing for quality-bandwidth tradeoffs.

### Understanding Bandwidth Control in EnCodec-based Models

EnCodec-based Vocos models support variable bandwidth settings through a `bandwidth_id` parameter. This parameter selects a specific embedding corresponding to a bandwidth value from the list: `[1.5, 3.0, 6.0, 12.0]` kbps.

```mermaid
flowchart TD
    subgraph "Conditional Generation Flow"
        AT["Audio Tokens"] --> CTF["codes_to_features()"]
        CTF --> F["Features"]
        
        BID["bandwidth_id<br>(0-3)"] --> D["decode()"]
        F --> D
        D --> AW["Audio Waveform"]
    end
    
    subgraph "Bandwidth ID Mapping"
        BID0["bandwidth_id=0"] --- BW0["1.5 kbps"]
        BID1["bandwidth_id=1"] --- BW1["3.0 kbps"]
        BID2["bandwidth_id=2"] --- BW2["6.0 kbps"]
        BID3["bandwidth_id=3"] --- BW3["12.0 kbps"]
    end
```

Sources: [README.md:52-65](), [vocos/pretrained.py:116-143]()

### Using Conditional Generation with Pre-trained Models

To use conditional generation with a pre-trained EnCodec-based Vocos model:

```python
import torch
from vocos import Vocos

# Load pre-trained model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Generate or load audio tokens
audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))  # 8 codebooks, 200 frames

# Convert tokens to features
features = vocos.codes_to_features(audio_tokens)

# Select bandwidth (0=1.5kbps, 1=3.0kbps, 2=6.0kbps, 3=12.0kbps)
bandwidth_id = torch.tensor([2])  # 6.0 kbps

# Decode features to audio with specified bandwidth
audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:52-65](), [vocos/pretrained.py:99-114]()

### Training Conditional Models with VocosEncodecExp

For training your own conditional Vocos models, you can use the `VocosEncodecExp` class which extends the base `VocosExp` class with conditional generation capabilities.

```mermaid
classDiagram
    class VocosExp {
        +feature_extractor
        +backbone
        +head
        +multiperioddisc
        +multiresddisc
        +training_step()
        +validation_step()
    }
    
    class VocosEncodecExp {
        +training_step()
        +validation_step()
    }
    
    VocosExp <|-- VocosEncodecExp
    
    note for VocosEncodecExp "Conditional GAN with bandwidth_id"
```

The `VocosEncodecExp` modifies the base experiment in several ways:

1. It uses conditional discriminators that are aware of the bandwidth setting
2. During training, it randomly selects a `bandwidth_id` for each step
3. During validation, it uses a fixed `bandwidth_id` (typically 0, corresponding to the lowest bandwidth)

Sources: [vocos/experiment.py:308-371]()

Example training configuration excerpt for a conditional model:

```yaml
model:
  class_path: vocos.experiment.VocosEncodecExp
  init_args:
    feature_extractor:
      class_path: vocos.feature_extractors.EncodecFeatures
      init_args:
        sample_rate: 24000
    backbone:
      class_path: vocos.models.VocosBackbone
      init_args:
        input_channels: 128
        hidden_channels: 512
        depth: 4
        use_ada_layer_norm: true
    head:
      class_path: vocos.heads.ISTFTHead
      init_args:
        hidden_channels: 512
        hop_length: 320
    sample_rate: 24000
    initial_learning_rate: 0.0002
    num_warmup_steps: 5000
```

Sources: [vocos/experiment.py:308-371]()

## Advanced Integration: Vocos with Bark Text-to-Audio Model

Vocos can be integrated with other audio generation models like Bark, a text-to-audio model developed by Suno AI. This integration allows for improved audio quality in text-to-speech applications.

### Integration Architecture

```mermaid
flowchart TD
    T["Text Input"] --> TS["text_to_semantic()"]
    TS --> ST["Semantic Tokens"]
    ST --> STA["semantic_to_audio_tokens()"]
    STA --> AT["Audio Tokens"]
    
    subgraph "EnCodec Pathway"
        AT --> CD["codec_decode()"]
        CD --> EA["EnCodec Audio"]
    end
    
    subgraph "Vocos Pathway"
        AT --> CTF["vocos.codes_to_features()"]
        BID["bandwidth_id"] --> D["vocos.decode()"]
        CTF --> D
        D --> VA["Vocos Audio"]
    end
```

Sources: [notebooks/Bark+Vocos.ipynb:27-241]()

### Integration Example

The integration involves:

1. Using Bark to generate semantic tokens from text
2. Converting semantic tokens to audio tokens
3. Using Vocos to convert these audio tokens to high-quality audio

Here's a simplified version of the process:

```python
# Generate semantic tokens from text
text_prompt = "So, you've heard about neural vocoding? We've been messing around with this new model called Vocos."
semantic_tokens = text_to_semantic(text_prompt)

# Convert semantic tokens to audio tokens
audio_tokens = semantic_to_audio_tokens(semantic_tokens)

# Convert to torch tensor and move to device
audio_tokens_torch = torch.from_numpy(audio_tokens).to(device)

# Use Vocos to generate audio
features = vocos.codes_to_features(audio_tokens_torch)
vocos_output = vocos.decode(features, bandwidth_id=torch.tensor([2], device=device))
```

The full implementation can be found in the Bark+Vocos notebook, which allows for comparison between EnCodec and Vocos audio quality when using the same audio tokens.

Sources: [notebooks/Bark+Vocos.ipynb:134-235]()

## Performance Optimization

When working with custom Vocos models, consider these performance optimization strategies:

| Optimization | Description | Impact |
|--------------|-------------|--------|
| Inference Mode | Use `@torch.inference_mode()` for inference | Reduces memory usage and improves speed |
| Batch Processing | Process multiple inputs in a single batch | More efficient GPU utilization |
| Mixed Precision | Use FP16 for training and inference | Faster computation with minimal quality loss |
| Device Placement | Keep tensors on the same device | Avoids unnecessary CPU-GPU transfers |
| JIT Compilation | Use torch.jit.script for deployment | Optimizes model execution |

Sources: [vocos/pretrained.py:81-114]()

## Advanced Debugging and Visualization

For debugging custom Vocos models, you can visualize intermediate outputs:

```python
# Extract and visualize features
with torch.no_grad():
    features = custom_vocos.feature_extractor(audio_input)
    backbone_output = custom_vocos.backbone(features)
    
    # Plot spectrograms
    import matplotlib.pyplot as plt
    plt.figure(figsize=(10, 4))
    plt.imshow(features[0].cpu().numpy(), aspect='auto', origin='lower')
    plt.title("Feature Extractor Output")
    plt.show()
```

The training pipeline in `VocosExp` includes built-in visualization tools that log spectrograms and audio samples to TensorBoard during training.

Sources: [vocos/experiment.py:164-186]()

---

# Page: Custom Model Creation

# Custom Model Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vocos/feature_extractors.py](vocos/feature_extractors.py)
- [vocos/heads.py](vocos/heads.py)
- [vocos/models.py](vocos/models.py)

</details>



This page details how to create and customize Vocos models by configuring different combinations of feature extractors, backbone architectures, and Fourier heads. For information about training custom models, see [Training Pipeline](#4).

## Architecture Components Overview

The Vocos architecture consists of three main components that can be customized:

1. **Feature Extractors**: Convert audio or tokens into features
2. **Backbone Networks**: Process features through deep neural networks 
3. **Fourier Heads**: Transform processed features into audio waveforms

```mermaid
flowchart TB
    subgraph "Custom Vocos Model"
        direction LR
        Input["Input<br>(Mel-spectrogram/EnCodec tokens)"] --> FeatureExt
        
        subgraph "1. Feature Extractor"
            FeatureExt["MelSpectrogramFeatures<br>or<br>EncodecFeatures"]
        end
        
        subgraph "2. Backbone Network"
            Backbone["VocosBackbone<br>or<br>VocosResNetBackbone"]
        end
        
        subgraph "3. Fourier Head"
            Head["ISTFTHead<br>or<br>IMDCTSymExpHead<br>or<br>IMDCTCosHead"]
        end
        
        FeatureExt --> Backbone --> Head --> Output["Audio Waveform"]
    end
```

Sources: [vocos/feature_extractors.py](), [vocos/models.py](), [vocos/heads.py]()

## Creating Custom Feature Extractors

The feature extractor processes the input data (mel-spectrograms or EnCodec tokens) before passing it to the backbone network.

### Mel-Spectrogram Feature Extractor

For tasks that involve generating audio from mel-spectrograms:

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +forward(audio: torch.Tensor, **kwargs) torch.Tensor
    }
    
    class MelSpectrogramFeatures {
        -mel_spec: torchaudio.transforms.MelSpectrogram
        -padding: str
        +__init__(sample_rate, n_fft, hop_length, n_mels, padding)
        +forward(audio, **kwargs)
    }
    
    FeatureExtractor <|-- MelSpectrogramFeatures
```

Configuration parameters:
- `sample_rate`: Audio sample rate (default: 24000 Hz)
- `n_fft`: FFT window size (default: 1024)
- `hop_length`: Hop length between frames (default: 256)
- `n_mels`: Number of mel frequency bins (default: 100)
- `padding`: Type of padding (default: "center")

Sources: [vocos/feature_extractors.py:28-49]()

### EnCodec Feature Extractor

For tasks involving EnCodec tokens (commonly used with text-to-audio models like Bark):

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +forward(audio: torch.Tensor, **kwargs) torch.Tensor
    }
    
    class EncodecFeatures {
        -encodec: EncodecModel
        -codebook_weights: nn.Parameter
        -bandwidths: List[float]
        +__init__(encodec_model, bandwidths, train_codebooks)
        +get_encodec_codes(audio)
        +forward(audio, **kwargs)
    }
    
    FeatureExtractor <|-- EncodecFeatures
```

Configuration parameters:
- `encodec_model`: EnCodec model version (options: "encodec_24khz" or "encodec_48khz")
- `bandwidths`: List of supported bandwidth values (default: [1.5, 3.0, 6.0, 12.0])
- `train_codebooks`: Whether to fine-tune EnCodec codebooks (default: False)

Sources: [vocos/feature_extractors.py:52-99]()

## Customizing the Backbone Network

The backbone network processes the features through multiple layers while maintaining the temporal resolution.

### VocosBackbone (ConvNeXt-based)

```mermaid
classDiagram
    class Backbone {
        <<abstract>>
        +forward(x: torch.Tensor, **kwargs) torch.Tensor
    }
    
    class VocosBackbone {
        -embed: nn.Conv1d
        -norm: nn.LayerNorm or AdaLayerNorm
        -convnext: nn.ModuleList
        -final_layer_norm: nn.LayerNorm
        +__init__(input_channels, dim, intermediate_dim, num_layers, layer_scale_init_value, adanorm_num_embeddings)
        +forward(x, **kwargs)
    }
    
    Backbone <|-- VocosBackbone
```

Configuration parameters:
- `input_channels`: Number of input feature channels
- `dim`: Hidden dimension of the model
- `intermediate_dim`: Intermediate dimension in ConvNeXt blocks
- `num_layers`: Number of ConvNeXt blocks
- `layer_scale_init_value`: Initial value for layer scaling (defaults to `1/num_layers`)
- `adanorm_num_embeddings`: Number of embeddings for conditional generation (None for non-conditional)

Sources: [vocos/models.py:26-89]()

### VocosResNetBackbone

```mermaid
classDiagram
    class Backbone {
        <<abstract>>
        +forward(x: torch.Tensor, **kwargs) torch.Tensor
    }
    
    class VocosResNetBackbone {
        -embed: nn.Conv1d (weight normalized)
        -resnet: nn.Sequential
        +__init__(input_channels, dim, num_blocks, layer_scale_init_value)
        +forward(x, **kwargs)
    }
    
    Backbone <|-- VocosResNetBackbone
```

Configuration parameters:
- `input_channels`: Number of input feature channels
- `dim`: Hidden dimension of the model
- `num_blocks`: Number of ResBlock1 blocks
- `layer_scale_init_value`: Initial value for layer scaling (defaults to `1/(num_blocks*3)`)

Sources: [vocos/models.py:92-118]()

## Selecting a Reconstruction Head

The Fourier head transforms the processed features into audio waveforms using different inverse Fourier transform methods.

```mermaid
classDiagram
    class FourierHead {
        <<abstract>>
        +forward(x: torch.Tensor) torch.Tensor
    }
    
    class ISTFTHead {
        -out: nn.Linear
        -istft: ISTFT
        +__init__(dim, n_fft, hop_length, padding)
        +forward(x)
    }
    
    class IMDCTSymExpHead {
        -out: nn.Linear
        -imdct: IMDCT
        -clip_audio: bool
        +__init__(dim, mdct_frame_len, padding, sample_rate, clip_audio)
        +forward(x)
    }
    
    class IMDCTCosHead {
        -out: nn.Linear
        -imdct: IMDCT
        -clip_audio: bool
        +__init__(dim, mdct_frame_len, padding, clip_audio)
        +forward(x)
    }
    
    FourierHead <|-- ISTFTHead
    FourierHead <|-- IMDCTSymExpHead
    FourierHead <|-- IMDCTCosHead
```

### ISTFTHead

Uses the Inverse Short-Time Fourier Transform (ISTFT) to generate audio waveforms.

Configuration parameters:
- `dim`: Hidden dimension from the backbone
- `n_fft`: Size of Fourier transform
- `hop_length`: Distance between neighboring sliding window frames
- `padding`: Type of padding (default: "same")

Sources: [vocos/heads.py:26-69]()

### IMDCTSymExpHead

Uses the Inverse Modified Discrete Cosine Transform (IMDCT) with symmetric exponential function.

Configuration parameters:
- `dim`: Hidden dimension from the backbone
- `mdct_frame_len`: Length of the MDCT frame
- `padding`: Type of padding (default: "same")
- `sample_rate`: Audio sample rate (optional, for perceptual scaling)
- `clip_audio`: Whether to clip audio to [-1.0, 1.0] (default: False)

Sources: [vocos/heads.py:72-127]()

### IMDCTCosHead

Uses the IMDCT with cosine parameterization (MDCT = exp(m) · cos(p)).

Configuration parameters:
- `dim`: Hidden dimension from the backbone
- `mdct_frame_len`: Length of the MDCT frame
- `padding`: Type of padding (default: "same") 
- `clip_audio`: Whether to clip audio to [-1.0, 1.0] (default: False)

Sources: [vocos/heads.py:130-164]()

## Assembling a Complete Model

To create a custom Vocos model, you need to combine the three main components:

```mermaid
flowchart LR
    subgraph "Component Selection Process"
        direction TB
        
        subgraph "Step 1: Choose Feature Extractor"
            FE1["MelSpectrogramFeatures<br>(for mel-spectrograms)"]
            FE2["EncodecFeatures<br>(for EnCodec tokens)"]
        end
        
        subgraph "Step 2: Choose Backbone"
            BB1["VocosBackbone<br>(ConvNeXt-based)"]
            BB2["VocosResNetBackbone<br>(ResNet-based)"]
        end
        
        subgraph "Step 3: Choose Fourier Head"
            H1["ISTFTHead"]
            H2["IMDCTSymExpHead"]
            H3["IMDCTCosHead"]
        end
        
        Step1 --> Step2 --> Step3 --> Final["Custom Vocos Model"]
    end
```

### Configuration Examples

Below are common model configurations for different use cases:

#### Mel-Spectrogram to Audio (ConvNeXt-based)

| Component | Class | Key Parameters |
|-----------|-------|----------------|
| Feature Extractor | `MelSpectrogramFeatures` | `sample_rate=24000, n_fft=1024, hop_length=256, n_mels=100` |
| Backbone | `VocosBackbone` | `input_channels=100, dim=512, intermediate_dim=1024, num_layers=12` |
| Fourier Head | `ISTFTHead` | `dim=512, n_fft=1024, hop_length=256` |

#### EnCodec to Audio with Conditional Generation

| Component | Class | Key Parameters |
|-----------|-------|----------------|
| Feature Extractor | `EncodecFeatures` | `encodec_model="encodec_24khz", bandwidths=[1.5, 3.0, 6.0, 12.0]` |
| Backbone | `VocosBackbone` | `input_channels=128, dim=512, intermediate_dim=1024, num_layers=12, adanorm_num_embeddings=4` |
| Fourier Head | `ISTFTHead` | `dim=512, n_fft=1024, hop_length=256` |

#### High Performance ResNet Configuration

| Component | Class | Key Parameters |
|-----------|-------|----------------|
| Feature Extractor | `MelSpectrogramFeatures` | `sample_rate=48000, n_fft=2048, hop_length=512, n_mels=128` |
| Backbone | `VocosResNetBackbone` | `input_channels=128, dim=768, num_blocks=24` |
| Fourier Head | `IMDCTSymExpHead` | `dim=768, mdct_frame_len=2048, sample_rate=48000` |

Sources: [vocos/feature_extractors.py](), [vocos/models.py](), [vocos/heads.py]()

## Model Construction Considerations

When creating a custom Vocos model, consider the following factors:

1. **Input type compatibility**: Ensure your feature extractor matches your input data type
2. **Dimensions**: Input and output dimensions must match between connected components
3. **Compute resources**: Larger models (more layers, higher dimensions) require more memory and processing power
4. **Conditional generation**: For bandwidth-controllable models, use `adanorm_num_embeddings` with `EncodecFeatures`
5. **Audio quality vs. speed**: Complex heads (like `IMDCTCosHead`) may provide better quality but at greater computational cost

Sources: [vocos/models.py](), [vocos/heads.py]()

## Initialization and Training

After defining your custom model architecture, you'll need to initialize it and prepare it for training. For detailed information on training, refer to [Training Pipeline](#4).

---

# Page: Conditional Generation

# Conditional Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/vocos-encodec.yaml](configs/vocos-encodec.yaml)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/experiment.py](vocos/experiment.py)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



## Purpose and Scope

This document explains how Vocos supports conditional generation using bandwidth parameters to control the quality-bandwidth tradeoff during audio synthesis. Unlike traditional audio generation which produces a fixed output for a given input, conditional generation allows the model to adjust its output characteristics based on specified conditions. This page focuses specifically on bandwidth conditioning with EnCodec tokens.

For information about using Vocos with pre-trained models, see [Using Pre-trained Models](#3), and for information about custom model creation, see [Custom Model Creation](#5.1).

## Bandwidth-Conditional Generation Overview

Vocos supports conditional generation through a bandwidth ID parameter that controls the quality and bitrate of the synthesized audio. This allows users to make quality-bandwidth tradeoffs depending on their application needs.

```mermaid
flowchart LR
    subgraph "Input"
        EncodecTokens["EnCodec Tokens"]
        BandwidthParam["Bandwidth Parameter<br>(1.5, 3.0, 6.0, or 12.0 kbps)"]
    end

    subgraph "Vocos Pipeline"
        EncodecFeatures["EncodecFeatures<br>Feature Extractor"]
        AdaptiveBackbone["VocosBackbone<br>with AdaLayerNorm"]
        ISTFTHead["ISTFT Head"]
    end

    subgraph "Output"
        AudioOutput["Audio Waveform"]
    end

    EncodecTokens --> EncodecFeatures
    BandwidthParam --> EncodecFeatures
    BandwidthParam --> AdaptiveBackbone
    EncodecFeatures --> AdaptiveBackbone
    AdaptiveBackbone --> ISTFTHead
    ISTFTHead --> AudioOutput

    classDef primary fill:#f9f,stroke:#333,stroke-width:2px;
    class BandwidthParam primary;
```

Sources: [vocos/pretrained.py:97-114](), [vocos/experiment.py:308-371](), [configs/vocos-encodec.yaml:36-51]()

## Bandwidth Conditioning Implementation

Vocos implements bandwidth conditioning using several key components:

1. **EnCodec Features**: The model extracts features from EnCodec tokens while considering bandwidth information
2. **Adaptive Layer Normalization**: The backbone uses this to adjust its processing based on bandwidth
3. **Conditional Discriminators**: During training, discriminators are also conditioned on bandwidth

```mermaid
classDiagram
    class VocosEncodecExp {
        feature_extractor: EncodecFeatures
        backbone: VocosBackbone
        head: ISTFTHead
        multiperioddisc: MultiPeriodDiscriminator
        multiresddisc: MultiResolutionDiscriminator
        training_step(batch, batch_idx, optimizer_idx)
        validation_step(batch, batch_idx)
    }

    class EncodecFeatures {
        encodec_model: str
        bandwidths: List[float]
        train_codebooks: bool
        __call__(audio)
    }

    class VocosBackbone {
        input_channels: int
        dim: int
        intermediate_dim: int
        num_layers: int
        adanorm_num_embeddings: int
        forward(x, bandwidth_id)
    }

    class AdaLayerNorm {
        weight: Parameter
        bias: Parameter
        embedding: Embedding
        forward(x, condition_idx)
    }

    VocosEncodecExp --> EncodecFeatures
    VocosEncodecExp --> VocosBackbone
    VocosBackbone --> AdaLayerNorm

    note for EncodecFeatures "Manages bandwidth parameters and extracts features"
    note for VocosBackbone "Uses adaptive layer normalization based on bandwidth ID"
    note for AdaLayerNorm "Adjusts normalization based on the condition index"
    note for VocosEncodecExp "Extends VocosExp to function as a conditional GAN"
```

Sources: [vocos/experiment.py:308-371](), [configs/vocos-encodec.yaml:36-51]()

### EnCodec Feature Extraction

The EnCodec feature extractor is configured with a list of bandwidth values:

```
feature_extractor:
  class_path: vocos.feature_extractors.EncodecFeatures
  init_args:
    encodec_model: encodec_24khz
    bandwidths: [1.5, 3.0, 6.0, 12.0]
    train_codebooks: false
```

These bandwidth values (in kbps) represent different quality levels for audio compression and generation. The index of each bandwidth in this list becomes its `bandwidth_id` used throughout the model.

Sources: [configs/vocos-encodec.yaml:36-41]()

### Adaptive Layer Normalization

The VocosBackbone model uses adaptive layer normalization (`AdaLayerNorm`) to condition its processing on the bandwidth ID:

```
backbone:
  class_path: vocos.models.VocosBackbone
  init_args:
    input_channels: 128
    dim: 384
    intermediate_dim: 1152
    num_layers: 8
    adanorm_num_embeddings: 4  # len(bandwidths)
```

The `adanorm_num_embeddings` parameter matches the number of bandwidths (4), allowing the backbone to adapt its processing based on the provided bandwidth ID.

Sources: [configs/vocos-encodec.yaml:43-51]()

### Conditional Training Process

The `VocosEncodecExp` class extends the base `VocosExp` experiment to implement conditional GAN training:

```mermaid
flowchart TD
    subgraph "VocosEncodecExp Training Process"
        TrainStep["training_step()"]
        RandomBandwidth["Generate Random<br>bandwidth_id"]
        BaseTraining["Call Parent Class<br>training_step()"]
        
        ValStep["validation_step()"]
        FixedBandwidth["Use Fixed<br>bandwidth_id = 0"]
        BaseVal["Call Parent Class<br>validation_step()"]
        
        ConditionalDisc["Initialize Conditional<br>Discriminators"]
    end
    
    TrainStep --> RandomBandwidth
    RandomBandwidth --> BaseTraining
    
    ValStep --> FixedBandwidth
    FixedBandwidth --> BaseVal
    
    subgraph "Conditional Discriminators"
        MultiPeriodDisc["MultiPeriodDiscriminator<br>with num_embeddings=4"]
        MultiResDisc["MultiResolutionDiscriminator<br>with num_embeddings=4"]
    end
    
    ConditionalDisc --> MultiPeriodDisc
    ConditionalDisc --> MultiResDisc
```

During training, the experiment:
1. Randomly selects a bandwidth ID for each step
2. Uses a fixed bandwidth ID (0, corresponding to 1.5 kbps) for validation
3. Passes this bandwidth ID to both the generator and discriminators

Sources: [vocos/experiment.py:308-371]()

## Using Conditional Generation

To use conditional generation with Vocos, load a pre-trained EnCodec model and specify the desired bandwidth ID when decoding:

```python
# Load a pre-trained EnCodec model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Convert EnCodec tokens to features
features = vocos.codes_to_features(audio_tokens)

# Decode with specific bandwidth ID
# bandwidth_id=0 -> 1.5 kbps (lowest quality, lowest bandwidth)
# bandwidth_id=1 -> 3.0 kbps
# bandwidth_id=2 -> 6.0 kbps
# bandwidth_id=3 -> 12.0 kbps (highest quality, highest bandwidth)
audio_output = vocos.decode(features, bandwidth_id=torch.tensor([2]))  # 6 kbps
```

The `bandwidth_id` parameter is a tensor containing the index of the desired bandwidth from the configured bandwidth list.

Sources: [notebooks/Bark+Vocos.ipynb:227-234](), [vocos/pretrained.py:99-114]()

### Integration with Bark Text-to-Audio Model

The following diagram illustrates how conditional generation with Vocos integrates with the Bark text-to-audio pipeline:

```mermaid
flowchart LR
    Text["Text Input"] --> BarkModel["Bark Model"]
    BarkModel --> EncodecTokens["EnCodec Tokens"]
    
    EncodecTokens --> CodeToFeatures["vocos.codes_to_features()"]
    BandwidthID["bandwidth_id=2<br>(6.0 kbps)"] --> VocosDecode["vocos.decode()"]
    
    CodeToFeatures --> Features["Features"]
    Features --> VocosDecode
    VocosDecode --> AudioOutput["Audio Output"]
    
    subgraph "Bark Model"
        TextToSemantic["text_to_semantic()"]
        SemanticToCoarse["generate_coarse()"]
        CoarseToFine["generate_fine()"]
    end
    
    subgraph "EnCodec Decoder Comparison"
        EncodecTokens -.-> EncodecDecode["codec_decode()"]
        EncodecDecode -.-> EncodecOutput["Lower Quality<br>Audio Output"]
    end
    
    classDef primary fill:#f9f,stroke:#333,stroke-width:2px;
    class BandwidthID,VocosDecode primary;
```

Sources: [notebooks/Bark+Vocos.ipynb:133-241]()

## Bandwidth Comparison

The following table shows the different bandwidth options available in the Vocos-EnCodec model:

| Bandwidth ID | Bitrate (kbps) | Quality Level | Use Case |
|--------------|----------------|--------------|----------|
| 0 | 1.5 | Low | Bandwidth-constrained environments, speech only |
| 1 | 3.0 | Medium-Low | Voice communications, simple audio |
| 2 | 6.0 | Medium-High | Standard audio playback, music reproduction |
| 3 | 12.0 | High | High-quality audio, detailed music reproduction |

Higher bandwidth values produce higher quality audio but require more bandwidth for transmission or storage. The conditional generation capability allows applications to dynamically select the appropriate quality-bandwidth tradeoff.

Sources: [configs/vocos-encodec.yaml:36-41](), [notebooks/Bark+Vocos.ipynb:231]()

## Technical Implementation Notes

1. The conditional `bandwidth_id` parameter is passed through the entire Vocos pipeline:
   - From feature extraction to backbone processing
   - Used in adaptive layer normalization
   - Affects the discriminator during training

2. The `VocosEncodecExp` class extends `VocosExp` to implement:
   - Conditional discriminators that understand bandwidth embeddings
   - Random bandwidth selection during training
   - Fixed bandwidth for validation

3. The `codes_to_features` method in the `Vocos` class converts EnCodec tokens to features that can be decoded with different bandwidth settings.

Sources: [vocos/pretrained.py:117-143](), [vocos/experiment.py:308-371]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/__init__.py](vocos/__init__.py)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This document provides a comprehensive reference for the Vocos API, focusing on the core classes and methods that enable audio waveform generation from acoustic features. For conceptual information about how Vocos works internally, see the [Core Architecture](#2) page.

## Overview of Vocos API

```mermaid
classDiagram
    class "Vocos" {
        +feature_extractor: FeatureExtractor
        +backbone: Backbone
        +head: FourierHead
        +__init__(feature_extractor, backbone, head)
        +from_pretrained(repo_id, revision) Vocos
        +from_hparams(config_path) Vocos
        +forward(audio_input, **kwargs) Tensor
        +decode(features_input, **kwargs) Tensor
        +codes_to_features(codes) Tensor
    }
    
    class "FeatureExtractor" {
        <<abstract>>
        +forward(audio_input, **kwargs) Tensor
    }
    
    class "Backbone" {
        <<abstract>>
        +forward(features, **kwargs) Tensor
    }
    
    class "FourierHead" {
        <<abstract>>
        +forward(backbone_output) Tensor
    }
    
    class "MelSpectrogramFeatures" {
        +forward(audio_input) Tensor
    }
    
    class "EncodecFeatures" {
        +encodec: EncodecModel
        +codebook_weights: Tensor
        +forward(audio_input, bandwidth_id) Tensor
    }
    
    "Vocos" o-- "FeatureExtractor"
    "Vocos" o-- "Backbone"
    "Vocos" o-- "FourierHead"
    
    "FeatureExtractor" <|-- "MelSpectrogramFeatures"
    "FeatureExtractor" <|-- "EncodecFeatures"
```

Sources: [vocos/pretrained.py:33-143]()

## Main Vocos Class

### `Vocos`

The primary entry point for using Vocos. This class wraps three key components (feature extractor, backbone, and head) into a unified interface for audio synthesis.

```mermaid
graph TD
    subgraph "Vocos API Flow"
        Input["Input"] -->|"1. Extract Features"| Features["Features"]
        Features -->|"2. Process with Backbone"| ProcessedFeatures["Processed Features"]
        ProcessedFeatures -->|"3. Generate with Head"| Audio["Audio Output"]
    end
    
    subgraph "Input Types"
        AudioWaveform["Audio Waveform"] -->|"vocos(y)"| Input
        MelSpectrogram["Mel-Spectrogram"] -->|"vocos.decode(mel)"| Features
        EncodecTokens["EnCodec Tokens"] -->|"vocos.codes_to_features(codes)"| Features
    end
```

Sources: [vocos/pretrained.py:33-143]()

### Constructor

```python
def __init__(self, feature_extractor: FeatureExtractor, backbone: Backbone, head: FourierHead)
```

**Parameters:**
- `feature_extractor`: Instance of a `FeatureExtractor` subclass 
- `backbone`: Instance of a `Backbone` subclass
- `head`: Instance of a `FourierHead` subclass

Sources: [vocos/pretrained.py:41-45]()

### Class Methods

#### `from_pretrained`

```python
@classmethod
def from_pretrained(cls, repo_id: str, revision: Optional[str] = None) -> Vocos
```

Creates a new Vocos model instance from a pretrained model stored in the Hugging Face model hub.

**Parameters:**
- `repo_id`: The repository ID (e.g., "charactr/vocos-mel-24khz")
- `revision`: Optional revision to load from the repository

**Returns:**
- A new `Vocos` instance with loaded weights

**Example:**
```python
vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")
```

Sources: [vocos/pretrained.py:62-79](), [README.md:34-38]()

#### `from_hparams`

```python
@classmethod
def from_hparams(cls, config_path: str) -> Vocos
```

Creates a model instance from hyperparameters in a YAML configuration file.

**Parameters:**
- `config_path`: Path to a YAML configuration file

**Returns:**
- A new `Vocos` instance configured per specifications

Sources: [vocos/pretrained.py:49-60]()

### Instance Methods

#### `forward`

```python
@torch.inference_mode()
def forward(self, audio_input: torch.Tensor, **kwargs: Any) -> torch.Tensor
```

Runs copy-synthesis from audio waveform. Extracts features from the input, then reconstructs the audio.

**Parameters:**
- `audio_input`: Tensor of shape (B, T), where B is batch size and T is waveform length
- `**kwargs`: Additional arguments passed to components (e.g., `bandwidth_id`)

**Returns:**
- Audio output tensor of shape (B, T)

**Example:**
```python
# Copy-synthesis with mel-spectrogram vocoder
y_hat = vocos(y)

# With EnCodec vocoder
bandwidth_id = torch.tensor([2])  # 6 kbps
y_hat = vocos(y, bandwidth_id=bandwidth_id)
```

Sources: [vocos/pretrained.py:81-97](), [README.md:43-49](), [README.md:70-76]()

#### `decode`

```python
@torch.inference_mode()
def decode(self, features_input: torch.Tensor, **kwargs: Any) -> torch.Tensor
```

Decodes audio waveform from pre-calculated features.

**Parameters:**
- `features_input`: Tensor of shape (B, C, L), where B is batch size, C is feature dimension, L is sequence length
- `**kwargs`: Additional arguments (e.g., `bandwidth_id` for EnCodec-based models)

**Returns:**
- Audio output tensor of shape (B, T)

**Example:**
```python
# For mel-spectrogram
mel = torch.randn(1, 100, 256)  # B, C, T
audio = vocos.decode(mel)

# For EnCodec
audio = vocos.decode(features, bandwidth_id=torch.tensor([2]))
```

Sources: [vocos/pretrained.py:99-114](), [README.md:36-38](), [README.md:63-64]()

#### `codes_to_features`

```python
@torch.inference_mode()
def codes_to_features(self, codes: torch.Tensor) -> torch.Tensor
```

Transforms EnCodec tokens into feature embeddings using the feature extractor's codebook weights.

**Parameters:**
- `codes`: Tensor of shape (K, L) or (K, B, L), where K is number of codebooks, B is batch size, L is sequence length

**Returns:**
- Features tensor of shape (B, C, L)

**Example:**
```python
audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))  # 8 codebooks, 200 frames
features = vocos.codes_to_features(audio_tokens)
```

Sources: [vocos/pretrained.py:116-143](), [README.md:60-62](), [notebooks/Bark+Vocos.ipynb:229-231]()

## Usage Examples

### Mel-Spectrogram to Audio

```python
import torch
from vocos import Vocos

vocos = Vocos.from_pretrained("charactr/vocos-mel-24khz")

mel = torch.randn(1, 100, 256)  # B, C, T
audio = vocos.decode(mel)
```

Sources: [README.md:29-38]()

### EnCodec Tokens to Audio

```python
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))  # 8 codebooks, 200 frames
features = vocos.codes_to_features(audio_tokens)
bandwidth_id = torch.tensor([2])  # 6 kbps

audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:54-64]()

### Copy-Synthesis from Audio File

```python
import torchaudio

y, sr = torchaudio.load(YOUR_AUDIO_FILE)
if y.size(0) > 1:  # mix to mono
    y = y.mean(dim=0, keepdim=True)
y = torchaudio.functional.resample(y, orig_freq=sr, new_freq=24000)

# Using the forward method (copy-synthesis)
y_hat = vocos(y)  # for mel-spectrogram model
# or
y_hat = vocos(y, bandwidth_id=bandwidth_id)  # for EnCodec model
```

Sources: [README.md:42-49](), [README.md:69-76]()

### Integration with Bark Text-to-Audio Model

```mermaid
graph TB
    subgraph "Bark Text-to-Audio"
        TextPrompt["Text Prompt"] -->|"text_to_semantic()"|SemanticTokens["Semantic Tokens"]
        SemanticTokens -->|"semantic_to_audio_tokens()"|AudioTokens["Audio Tokens (EnCodec)"]
    end
    
    subgraph "Audio Decoding"
        AudioTokens -->|"vocos.codes_to_features()"|Features["Feature Embeddings"]
        Features -->|"vocos.decode(features, bandwidth_id)"|VocosAudio["Vocos Audio"]
        
        AudioTokens -->|"codec_decode()"|EncodecAudio["EnCodec Audio"]
    end
```

Example code for Bark integration:

```python
from bark import text_to_semantic
import torch

# Load Vocos model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz").to(device)

# Generate tokens with Bark
text_prompt = "..."
semantic_tokens = text_to_semantic(text_prompt)
audio_tokens = semantic_to_audio_tokens(semantic_tokens)

# Convert to audio with Vocos
audio_tokens_torch = torch.from_numpy(audio_tokens).to(device)
features = vocos.codes_to_features(audio_tokens_torch)
bandwidth_id = torch.tensor([2], device=device)  # 6 kbps
vocos_output = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [notebooks/Bark+Vocos.ipynb:134-159](), [notebooks/Bark+Vocos.ipynb:229-234]()

## Supported Models

| Model Name | Dataset | Training Iterations | Parameters |
|------------|---------|---------------------|------------|
| [charactr/vocos-mel-24khz](https://huggingface.co/charactr/vocos-mel-24khz) | LibriTTS | 1M | 13.5M |
| [charactr/vocos-encodec-24khz](https://huggingface.co/charactr/vocos-encodec-24khz) | DNS Challenge | 2M | 7.9M |

Sources: [README.md:84-88]()

## Module Import

The main `Vocos` class is accessible through:

```python
from vocos import Vocos
```

Sources: [vocos/__init__.py:1]()

## Installation

```bash
# For inference only
pip install vocos

# For training capabilities
pip install vocos[train]
```

Sources: [README.md:11-23]()

For information about the core architecture components (feature extractors, backbones, and heads), see the [Core Architecture](#2) page.

For details on training your own models, see the [Training Pipeline](#4) page.