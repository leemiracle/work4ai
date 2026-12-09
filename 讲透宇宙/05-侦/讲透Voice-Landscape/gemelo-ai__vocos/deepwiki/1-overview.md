<!-- source: DeepWiki mcp.deepwiki.com · repo gemelo-ai/vocos · page 1 Overview · fetched 2026-12-09 -->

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

