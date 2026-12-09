<!-- source: DeepWiki mcp.deepwiki.com · repo yxlllc/DDSP-SVC · page 5 Feature Extraction and Enhancement · fetched 2026-12-09 -->

# Feature Extraction and Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddsp/vocoder.py](ddsp/vocoder.py)
- [enhancer.py](enhancer.py)
- [nsf_hifigan/models.py](nsf_hifigan/models.py)
- [nsf_hifigan/nvSTFT.py](nsf_hifigan/nvSTFT.py)

</details>



This page documents the feature extraction and audio enhancement components in the DDSP-SVC voice conversion system. These components are critical for converting source audio into high-quality target voice.

Feature extraction transforms raw audio into representations needed for model training and inference, while enhancement improves the output audio quality. For information about model architectures, see [Model Architectures](#2), and for inference systems, see [Inference Systems](#4).

## Overview of Feature Extraction and Enhancement

The DDSP-SVC system employs multiple feature extractors to capture essential characteristics of speech, and an enhancer to improve synthesized audio quality.

```mermaid
flowchart LR
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["F0 Extraction"]
    B --> C2["Volume Extraction"] 
    B --> C3["Unit Encoding"]
    
    C1 --> |"f0"| D["DDSP Model"]
    C2 --> |"volume"| D
    C3 --> |"encoded units"| D
    
    D --> |"raw audio"| E["NSF-HiFiGAN Enhancer"]
    E --> F["Enhanced Audio Output"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [ddsp/vocoder.py:22-467](), [enhancer.py:8-115]()

## Feature Extraction

Feature extraction involves three key components:

1. **F0 (Pitch) Extraction**: Extracts the fundamental frequency contour
2. **Volume Extraction**: Computes the volume envelope
3. **Unit Encoding**: Encodes audio into semantic/content units

### F0 Extraction

The `F0_Extractor` class supports multiple pitch extraction algorithms, each with different characteristics and trade-offs.

```mermaid
classDiagram
    class "F0_Extractor" {
        +String f0_extractor
        +int sample_rate
        +int hop_size
        +float f0_min
        +float f0_max
        +extract(audio, uv_interp, device, silence_front)
    }
    
    "F0_Extractor" --> "parselmouth"
    "F0_Extractor" --> "dio"
    "F0_Extractor" --> "harvest"
    "F0_Extractor" --> "crepe"
    "F0_Extractor" --> "rmvpe"
    "F0_Extractor" --> "fcpe"
    
    class "parselmouth" {
        "Praat-based pitch tracking"
    }
    class "dio" {
        "Fast F0 estimation algorithm"
    }
    class "harvest" {
        "Accurate F0 estimation"
    }
    class "crepe" {
        "Neural pitch estimator"
    }
    class "rmvpe" {
        "Robust mixed voice pitch estimator"
    }
    class "fcpe" {
        "Fast and accurate CNN-based pitch estimator"
    }
```

Sources: [ddsp/vocoder.py:22-144]()

The F0 extraction methods vary in accuracy, speed, and robustness:

| Extractor | Description | Strengths | Weaknesses |
|-----------|-------------|-----------|------------|
| parselmouth | Praat-based algorithm | Accurate for clean speech | Sensitive to noise |
| dio | Fast F0 estimation | Computationally efficient | May miss certain pitch details |
| harvest | Accurate F0 estimation | Better accuracy than dio | Slower than dio |
| crepe | Neural pitch estimator | Robust, handles noisy inputs | GPU-intensive, slower |
| rmvpe | Robust mixed voice pitch estimator | Excellent for mixed voice sources | Requires model loading |
| fcpe | Fast CNN-based pitch estimator | Fast and accurate | Requires model loading |

The extraction process typically follows these steps:
1. Calculate number of frames based on audio length and hop size
2. Apply the selected algorithm to extract pitch values
3. Optional interpolation for unvoiced segments

### Volume Extraction

The `Volume_Extractor` class calculates the volume envelope of the audio signal:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Square Signal"]
    B --> C["Sliding Window Mean"]
    C --> D["Square Root"]
    D --> E["Volume Envelope"]
```

Sources: [ddsp/vocoder.py:147-157]()

The volume extraction algorithm:
1. Squares the audio signal to get energy
2. Applies a sliding window to calculate mean energy per frame
3. Takes the square root to convert back to amplitude scale

### Unit Encoding

The `Units_Encoder` class extracts semantic content from speech using various pre-trained encoders:

```mermaid
classDiagram
    class "Units_Encoder" {
        +String encoder
        +String encoder_ckpt
        +int encoder_sample_rate
        +int encoder_hop_size
        +encode(audio, sample_rate, hop_size)
    }
    
    "Units_Encoder" --> "Audio2HubertSoft"
    "Units_Encoder" --> "Audio2ContentVec"
    "Units_Encoder" --> "Audio2HubertBase"
    "Units_Encoder" --> "CNHubertSoftFish"
    "Units_Encoder" --> "Audio2ContentVec768"
    "Units_Encoder" --> "Audio2HubertBase768"
    
    class "Audio2HubertSoft" {
        +forward(audio)
    }
    class "Audio2ContentVec" {
        +__call__(audio)
    }
    class "Audio2HubertBase" {
        +__call__(audio)
    }
    class "CNHubertSoftFish" {
        +forward(audio)
    }
    class "Audio2ContentVec768" {
        +__call__(audio)
    }
    class "Audio2HubertBase768" {
        +__call__(audio)
    }
```

Sources: [ddsp/vocoder.py:159-464]()

The unit encoding process:
1. Resamples audio to the encoder's expected sample rate (typically 16kHz)
2. Passes the audio through the selected encoder model
3. Extracts features from a specific layer of the model
4. Aligns the extracted features to match the frame rate of other features

Available encoders include:
- **HubertSoft**: Soft labels from Hubert model
- **ContentVec**: Content vector encoder focused on semantic content
- **HubertBase/Large**: Different sizes of HuBERT model with various output dimensions
- **CNHubertSoftFish**: Chinese Hubert model with top-k gating mechanism

## Audio Enhancement

The audio enhancement component improves the quality of synthesized speech using neural vocoder technology.

### NSF-HiFiGAN Enhancer

The `Enhancer` class uses NSF-HiFiGAN to enhance DDSP-generated audio:

```mermaid
flowchart LR
    A["DDSP Output"] --> B["Resample to Enhancer Rate"]
    B --> C["Extract Mel Spectrogram"]
    F0["F0 Trajectory"] --> D["Align F0 to Mel Frames"]
    C --> E["NSF-HiFiGAN Generator"]
    D --> E
    E --> F["Enhanced Audio"]
    
    subgraph "NsfHifiGAN"
    C
    D
    E
    end
```

Sources: [enhancer.py:8-115](), [nsf_hifigan/models.py:15-264]()

The enhancement process involves:
1. Resampling DDSP output to the enhancer's sample rate
2. Extracting mel-spectrogram from DDSP audio
3. Aligning F0 to match the mel-spectrogram frame rate
4. Passing both through the NSF-HiFiGAN generator
5. Generating enhanced audio that preserves pitch and timing while improving quality

The NSF-HiFiGAN generator combines:
- Neural source excitation using harmonic sine generation
- Convolutional upsampling networks
- ResBlock-based refinement

```mermaid
classDiagram
    class "Enhancer" {
        +String enhancer_type
        +String enhancer_ckpt
        +enhance(audio, sample_rate, f0, hop_size, adaptive_key, silence_front)
    }
    
    class "NsfHifiGAN" {
        +forward(audio, f0)
        +sample_rate()
        +hop_size()
    }
    
    class "Generator" {
        +SourceModuleHnNSF m_source
        +forward(mel, f0)
    }
    
    "Enhancer" --> "NsfHifiGAN"
    "NsfHifiGAN" --> "Generator"
    "Generator" --> "SourceModuleHnNSF"
    "Generator" --> "ResBlock1"
    "Generator" --> "ResBlock2"
```

Sources: [enhancer.py:8-115](), [nsf_hifigan/models.py:15-274](), [nsf_hifigan/nvSTFT.py:59-124]()

The NSF-HiFiGAN combines neural source-filter synthesis with the HiFiGAN vocoder architecture:

| Component | Purpose |
|-----------|---------|
| SourceModuleHnNSF | Generates harmonic sine waves based on F0 |
| ConvTranspose Upsamples | Gradually increase resolution of audio |
| ResBlocks | Refine audio quality through residual connections |
| STFT | Converts audio to mel-spectrogram for processing |

## Integration with Voice Conversion Pipeline

Feature extraction and enhancement are integrated into the DDSP-SVC pipeline as follows:

```mermaid
flowchart TB
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["F0_Extractor"]
    B --> C2["Volume_Extractor"]
    B --> C3["Units_Encoder"]
    
    C1 --> |"f0_frames"| D["DDSP Model"]
    C2 --> |"volume_frames"| D
    C3 --> |"units_frames"| D
    E["Speaker ID"] --> D
    
    D --> |"audio signal"| F["Direct Output"]
    D --> |"audio signal"| G["Enhancer"]
    
    G --> H["Enhanced Output"]
    
    subgraph "Training Process"
    I["Audio Dataset"] --> J["Extract Features"]
    J --> K["Train DDSP Model"]
    end
```

Sources: [ddsp/vocoder.py:22-467](), [enhancer.py:8-115]()

During inference, the feature extraction and enhancement pipeline:
1. Extracts F0, volume, and units from source audio
2. Passes these features to the DDSP model with target speaker ID
3. Generates raw audio using the DDSP synthesizer
4. Optionally enhances the output using NSF-HiFiGAN
5. Produces the final high-quality voice conversion result

## Key Parameters and Configuration

The feature extraction and enhancement components have several important parameters:

### F0 Extraction Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| f0_extractor | Algorithm for pitch extraction | "parselmouth", "dio", "harvest", "crepe", "rmvpe", "fcpe" |
| f0_min | Minimum F0 frequency in Hz | 65-80 Hz |
| f0_max | Maximum F0 frequency in Hz | 800-1000 Hz |
| hop_size | Frame spacing in samples | 512 |

### Unit Encoder Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| encoder | Type of encoder | "hubertsoft", "contentvec", "hubertbase", etc. |
| encoder_ckpt | Path to encoder model checkpoint | "hubert_soft.pt", "vec768_l12.pt" |
| encoder_sample_rate | Sample rate for encoder input | 16000 Hz |
| encoder_hop_size | Hop size used by encoder | 320 |

### Enhancer Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| enhancer_type | Type of enhancer | "nsf-hifigan" |
| enhancer_ckpt | Path to enhancer model checkpoint | "nsf_hifigan_20221211.pt" |
| adaptive_key | Pitch adjustment for better enhancement | 0-12 or "auto" |

These parameters can be adjusted to optimize the voice conversion quality for different speakers and recording conditions.

---

