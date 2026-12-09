# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



## Purpose and Scope

So-VITS-SVC is a singing voice conversion framework that enables the transformation of one voice to another while preserving the original pitch and musical expression. This project differs fundamentally from text-to-speech (TTS) systems like VITS, as it focuses on voice conversion rather than generating speech from text. So-VITS-SVC uses a speech content encoder to extract features from the source audio, which are then directly fed into a modified VITS model without requiring an intermediate text representation.

This document provides a technical overview of the So-VITS-SVC system, explaining its architecture, key components, and how they interact to achieve high-quality singing voice conversion.

Sources: [README.md:20-21]()

## System Architecture

So-VITS-SVC consists of several interconnected components working together to convert singing voices. The following diagram illustrates the high-level architecture:

```mermaid
flowchart TB
    subgraph "Data Processing"
        Raw["Raw Audio"] --> Preprocess["Preprocessing"]
        Preprocess --> FeatureExtraction["Feature Extraction"]
    end
    
    subgraph "Model Components"
        SpeechEncoder["Speech Encoder<br>(ContentVec/HubertSoft/etc)"]
        F0Predictor["F0 Predictor<br>(RMVPE/CREPE/etc)"]
        SynthesizerTrn["SynthesizerTrn<br>(Main Model)"]
        NSFHifiGAN["NSF-HiFiGAN<br>(Vocoder)"]
    end
    
    subgraph "Training Process"
        FeatureExtraction --> |"Hubert Features"| SynthesizerTrn
        FeatureExtraction --> |"F0 Curves"| SynthesizerTrn
        SpeechEncoder --> SynthesizerTrn
        F0Predictor --> SynthesizerTrn
        NSFHifiGAN --> SynthesizerTrn
    end
    
    subgraph "Inference Pipeline"
        SourceAudio["Source Audio"] --> InferenceFeatures["Extract Features"]
        InferenceFeatures --> InferenceModel["Apply Model"]
        InferenceModel --> |"Optional"| Enhancements["Enhancements<br>(Shallow Diffusion/HIFIGAN)"]
        Enhancements --> ConvertedAudio["Converted Audio"]
    end
```

Sources: [README.md:46-48](), [README.md:51-57]()

The system consists of four main parts:
1. **Data Processing**: Converts raw audio into features suitable for training
2. **Model Components**: The core neural network components that perform voice conversion
3. **Training Process**: How the model learns to convert voices
4. **Inference Pipeline**: How the trained model is used to convert new audio

## Key Components

### Speech Encoders

So-VITS-SVC supports multiple speech encoders that extract content features from audio:

| Encoder | Description | Configuration |
|---------|-------------|---------------|
| ContentVec | Uses the 12th layer of Transformer output | "speech_encoder": "vec768l12" |
| ContentVec (smaller) | Uses the 9th layer | "speech_encoder": "vec256l9" |
| HubertSoft | Alternative encoder | "speech_encoder": "hubertsoft" |
| Whisper-PPG | Based on OpenAI's Whisper | "speech_encoder": "whisper-ppg" |
| CNHubertLarge | Chinese Hubert Large model | "speech_encoder": "cnhubertlarge" |
| DPHubert | Distilled and pruned Hubert | "speech_encoder": "dphubert" |
| WavLM | Large-scale self-supervised model | "speech_encoder": "wavlmbase+" |

The speech encoder extracts content information from the source audio while preserving the pitch and intonation patterns.

Sources: [README.md:84-126]()

### F0 Predictors

F0 (fundamental frequency) predictors extract and process pitch information:

| F0 Predictor | Description |
|--------------|-------------|
| RMVPE | Robust Model for Vocal Pitch Estimation (recommended) |
| CREPE | Convolutional Representation for Pitch Estimation |
| Dio | Fast and reliable F0 estimation from World vocoder |
| Parselmouth (PM) | Python interface to Praat |
| Harvest | High-performance F0 estimator from World vocoder |
| FCPE | Fast Context-based Pitch Estimator (preview) |

Sources: [README.md:174-193](), [README.md:314-327]()

### Vocoder and Enhancement

So-VITS-SVC uses NSF-HiFiGAN as its primary vocoder to solve sound interruption problems common in singing voice synthesis:

| Component | Description |
|-----------|-------------|
| NSF-HiFiGAN | Neural source-filter HiFiGAN vocoder |
| NSF-Snake-HiFiGAN | Variant with Snake activation functions |
| Shallow Diffusion | Optional enhancement using diffusion models |

Sources: [README.md:159-171](), [README.md:305-310]()

## Core Model Architecture

The heart of So-VITS-SVC is the `SynthesizerTrn` model, which is a modified version of the VITS architecture adapted for voice conversion:

```mermaid
flowchart LR
    subgraph "Input Features"
        HubertFeatures["Hubert Features"]
        F0["F0 (Pitch)"]
        SpeakerID["Speaker ID"]
        Volume["Volume (Optional)"]
    end
    
    subgraph "SynthesizerTrn"
        PosteriorEncoder["Posterior Encoder"]
        Flow["Flow (Residual/Transformer Coupling)"]
        F0Decoder["F0 Decoder (Optional)"]
        Decoder["Decoder"]
        
        HubertFeatures --> PosteriorEncoder
        PosteriorEncoder --> Flow
        Flow --> Decoder
        F0 --> Decoder
        SpeakerID --> Decoder
        Volume --> Decoder
        F0 --> |"Auto F0"| F0Decoder --> Decoder
    end
    
    subgraph "Discriminator"
        MPD["MultiPeriodDiscriminator"]
        Decoder --> MPD
    end
    
    Decoder --> Audio["Generated Audio"]
```

Sources: [README.md:46-48]()

The model replaces the text encoder from the original VITS with a content encoder that processes speech features directly. This allows it to preserve the original pitch and intonation while changing the voice characteristics.

## Data Processing Pipeline

The data processing pipeline prepares raw audio for training:

```mermaid
flowchart LR
    RawAudio["Raw Audio Files"] --> Slicing["Audio Slicing<br>(5-15s segments)"]
    Slicing --> Resampling["Resample to 44.1kHz"]
    Resampling --> Normalization["Audio Normalization"]
    Normalization --> Split["Train/Validation Split"]
    Split --> ConfigGen["Config Generation"]
    ConfigGen --> FeatureExtraction["Feature Extraction"]
    
    subgraph "Feature Extraction"
        HubertExtract["Extract Hubert<br>Features"]
        F0Extract["Extract F0"]
        VolumeExtract["Extract Volume<br>(Optional)"]
        
        HubertExtract --> F0Extract
        F0Extract --> VolumeExtract
    end
    
    FeatureExtraction --> TrainingData["Processed<br>Training Data"]
```

Sources: [README.md:192-346]()

Key preprocessing steps include:
1. **Audio Slicing**: Cutting audio into manageable segments (5-15 seconds)
2. **Resampling**: Converting audio to 44.1kHz and mono
3. **Feature Extraction**: Extracting Hubert features, F0, and optionally volume information

## Training Process

So-VITS-SVC training involves two main components:

1. **Main SVC Model Training**: Training the `SynthesizerTrn` model
2. **Optional Diffusion Model Training**: Training a shallow diffusion model for enhancement

```mermaid
flowchart TB
    subgraph "Main Model Training"
        TrainingData["Processed Training Data"] --> MainTraining["train.py"]
        MainTraining --> MainModel["SVC Main Model<br>(G_*.pth, D_*.pth)"]
    end
    
    subgraph "Optional Training"
        DiffusionTraining["train_diff.py"] --> DiffusionModel["Diffusion Model<br>(*.pt)"]
        ClusterTraining["train_cluster.py"] --> ClusterModel["Cluster Model<br>(kmeans_10000.pt)"]
        IndexTraining["train_index.py"] --> FeatureIndex["Feature Index<br>(feature_and_index.pkl)"]
    end
    
    MainModel --> Inference["Inference"]
    DiffusionModel --> |"Optional"| Inference
    ClusterModel --> |"Optional"| Inference
    FeatureIndex --> |"Optional"| Inference
```

Sources: [README.md:348-362](), [README.md:416-446]()

## Inference Pipeline

The inference process converts source audio into the target voice:

```mermaid
sequenceDiagram
    participant Source as "Source Audio"
    participant Encoder as "Speech Encoder"
    participant F0 as "F0 Predictor"
    participant SVC as "SVC Model"
    participant Enhancer as "Enhancers (Optional)"
    participant Target as "Converted Audio"
    
    Source->>Encoder: Extract content features
    Source->>F0: Extract F0 features
    
    Encoder->>SVC: Hubert features
    F0->>SVC: F0 curves
    Note over SVC: Apply speaker ID and pitch shift
    
    alt Using Cluster/Feature Retrieval
        SVC->>SVC: Apply timbre leakage control
    end
    
    alt Using Auto F0
        SVC->>SVC: Predict F0
    end
    
    SVC->>Enhancer: Raw converted audio
    
    alt Using Shallow Diffusion
        Enhancer->>Target: Apply diffusion model
    else Using NSF-HiFiGAN
        Enhancer->>Target: Apply NSF-HiFiGAN
    else No Enhancement
        SVC->>Target: Direct output
    end
```

Sources: [README.md:363-402]()

## Advanced Features

So-VITS-SVC includes several advanced features that can enhance conversion quality:

### Timbre Control Methods

| Feature | Description |
|---------|-------------|
| Cluster-based Timbre Control | Reduces timbre leakage with K-means clustering |
| Feature Retrieval | Improves timbre control with feature similarity search |
| Speaker Mixing | Combines multiple speakers for blended voices |
| Shallow Diffusion | Applies diffusion models to improve audio quality |

Sources: [README.md:409-446](), [README.md:458-491]()

### Model Export and Deployment

So-VITS-SVC models can be exported to ONNX format for deployment in various environments:

```mermaid
flowchart LR
    TrainedModel["Trained Model<br>(model.pth)"] --> Compress["compress_model.py<br>(Optional)"]
    Compress --> ReleasedModel["Compressed Model<br>(release.pth)"]
    ReleasedModel --> OnnxExport["onnx_export.py"]
    OnnxExport --> OnnxModel["ONNX Model<br>(model.onnx)"]
    OnnxModel --> Deployment["Deployment<br>(MoeVoiceStudio, etc)"]
```

Sources: [README.md:447-457](), [README.md:493-504]()

## Summary

So-VITS-SVC provides a comprehensive framework for high-quality singing voice conversion. By combining elements from VITS architecture with content encoders, it enables voice conversion that preserves musical expression. The system's modular design allows for flexibility in choosing speech encoders, F0 predictors, and enhancement methods, while advanced features like timbre control and speaker mixing provide additional creative possibilities.

Sources: [README.md:20-21](), [README.md:46-48]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This page introduces the fundamental concepts and terminology specific to so-vits-svc, a singing voice conversion framework. It explains the core technologies, components, and principles that form the basis of the system. For system architecture details, see [System Architecture](#1.2).

## What is so-vits-svc?

so-vits-svc (SoftVC VITS Singing Voice Conversion) is a framework designed for converting singing voices from one timbre to another while preserving the original pitch, rhythm, and content. Unlike text-to-speech (TTS) systems that generate speech from text, so-vits-svc focuses on voice conversion, particularly for singing voices.

```mermaid
flowchart LR
    subgraph "so-vits-svc Core Concept"
        direction TB
        Input["Input Source Audio"] --> Feature["Content Feature Extraction"]
        Feature --> Synthesis["Voice Synthesis"]
        Synthesis --> Output["Converted Output Audio"]
        
        F0["Pitch Information (F0)"] --> Synthesis
        Speaker["Target Speaker Identity"] --> Synthesis
    end
```

Sources: [README.md:20-21]()

## Core Technologies

so-vits-svc combines several key technologies to achieve high-quality singing voice conversion:

1. **SoftVC** - Content encoder that extracts speech features
2. **VITS** - Variational Inference with adversarial learning for high-quality synthesis
3. **NSF-HiFiGAN** - Neural source-filter HiFi-GAN vocoder for solving sound interruption issues

```mermaid
flowchart TD
    subgraph "Core Technologies"
        direction LR
        SoftVC["SoftVC Content Encoder"] --> VITS["VITS Synthesizer"]
        F0["F0 Prediction"] --> VITS
        VITS --> NSFHG["NSF-HiFiGAN Vocoder"]
        NSFHG --> Output["Converted Audio"]
    end
```

Sources: [README.md:48-49]()

### Difference from Text-to-Speech

It's important to note that so-vits-svc fundamentally differs from VITS used for text-to-speech:

| Aspect | so-vits-svc | VITS (Original) |
|--------|-------------|----------------|
| Purpose | Singing Voice Conversion (SVC) | Text-to-Speech (TTS) |
| Input | Audio content features + F0 | Text |
| Focus | Preserves singing expression, pitch, and rhythm | Generates speech from text |
| Models | Not interchangeable with TTS | Not capable of SVC tasks |

Sources: [README.md:21]()

## Key Components

### Speech Encoders

Speech encoders extract content features from the source audio. so-vits-svc supports multiple speech encoders:

```mermaid
flowchart LR
    Audio["Source Audio"] --> Encoder["Speech Encoder"]
    Encoder --> Features["Content Features"]
    
    subgraph "Available Encoders"
        CV["ContentVec\n(vec768l12/vec256l9)"]
        HS["HubertSoft"]
        WP["Whisper-PPG"]
        CN["CNHubertLarge"]
        DP["DPHubert"]
        WL["WavLMBase+"]
    end
```

| Encoder | Description | Model File |
|---------|-------------|------------|
| ContentVec | Transformer-based, layer 12 (768-dim) or layer 9 (256-dim) | `checkpoint_best_legacy_500.pt` |
| HubertSoft | Soft version of Hubert | `hubert-soft-0d54a1f4.pt` |
| Whisper-PPG | Based on OpenAI's Whisper | `medium.pt`/`large-v2.pt` |
| CNHubertLarge | Chinese Hubert Large | `chinese-hubert-large-fairseq-ckpt.pt` |
| DPHubert | Distilled and Pruned Hubert | `DPHuBERT-sp0.75.pth` |
| WavLMBase+ | WavLM Base+ | `WavLM-Base+.pt` |

Sources: [README.md:82-141]()

### F0 Predictors

F0 (fundamental frequency) predictors extract pitch information from the source audio, which is essential for preserving singing melody:

```mermaid
flowchart LR
    Audio["Source Audio"] --> F0Pred["F0 Predictor"]
    F0Pred --> F0["Pitch Contour (F0)"]
    
    subgraph "Available F0 Predictors"
        CREPE["CREPE"]
        DIO["DIO"]
        PM["Parselmouth (PM)"]
        HARVEST["Harvest"]
        RMVPE["RMVPE"]
        FCPE["FCPE"]
    end
```

| F0 Predictor | Description | Best Use Case |
|--------------|-------------|--------------|
| CREPE | Convolutional Representation for Pitch Estimation | Noisy datasets |
| DIO | Fast F0 estimation based on period extraction | General use |
| Parselmouth (PM) | Python interface to Praat | General use (default) |
| Harvest | High-performance F0 estimator | Clean audio |
| RMVPE | Robust Model for Vocal Pitch Estimation | Polyphonic music |
| FCPE | Fast Context-based Pitch Estimator | Real-time conversion |

Sources: [README.md:174-193]()

### SynthesizerTrn

The SynthesizerTrn is the core model that performs the voice conversion. It takes the content features and F0 information and generates the converted voice with the target timbre.

```mermaid
flowchart TD
    Content["Content Features"] --> SynthTrn["SynthesizerTrn"]
    F0["F0 Information"] --> SynthTrn
    Speaker["Speaker Embedding"] --> SynthTrn
    Vol["Volume Embedding (Optional)"] --> SynthTrn
    
    SynthTrn --> Flow["Flow Modules"]
    SynthTrn --> Decoder["Decoder"]
    
    Flow --> Decoder
    Decoder --> Audio["Converted Audio"]
    
    subgraph "Training Components"
        Disc["MultiPeriodDiscriminator"]
        SynthTrn --> Disc
    end
```

Sources: [README.md:52-53]()

### Vocoders

Vocoders convert spectral representations back to waveforms. so-vits-svc uses specialized vocoders:

| Vocoder | Description |
|---------|-------------|
| NSF-HiFiGAN | Neural source-filter HiFiGAN, solves sound interruption problems |
| NSF-Snake-HiFiGAN | Variant with Snake activation functions for better handling of periodic functions |

Sources: [README.md:48-49](), [README.md:306-310]()

## Voice Conversion Process

The complete voice conversion process involves several steps:

```mermaid
sequenceDiagram
    participant Input as Source Audio
    participant Prep as Preprocessing
    participant Feat as Feature Extraction
    participant Conv as Conversion
    participant Out as Output Audio
    
    Input->>Prep: Input audio file
    Prep->>Prep: Resample to 44.1kHz
    Prep->>Prep: Normalize audio
    
    Prep->>Feat: Processed audio
    Feat->>Feat: Extract speech features (HuBERT/ContentVec)
    Feat->>Feat: Extract F0 with selected predictor
    
    Feat->>Conv: Speech features + F0
    Note over Conv: SynthesizerTrn processing
    Conv->>Conv: Apply target speaker embedding
    Conv->>Conv: Generate converted spectrogram
    Conv->>Conv: Apply NSF-HiFiGAN vocoder
    
    Conv->>Out: Converted audio
```

The process preserves the original content, melody, and rhythm while changing the timbre to match the target speaker.

Sources: [README.md:365-401]()

## Advanced Concepts

### Shallow Diffusion

Shallow diffusion is a technique to improve audio quality and reduce electrical sound artifacts:

```mermaid
flowchart LR
    subgraph "Shallow Diffusion Process"
        direction TB
        Base["Base Model Output"] --> Diff["Diffusion Model"]
        Mel["Mel-spectrogram"] --> Diff
        Diff --> Enhanced["Enhanced Output"]
    end
```

The diffusion model works by gradually denoising the spectrogram, achieving higher quality audio conversion.

Sources: [README.md:72-74](), [README.md:355-362]()

### Feature Clustering and Retrieval

These techniques help reduce timbre leakage (unwanted characteristics of the source voice appearing in the output):

```mermaid
flowchart LR
    subgraph "Timbre Control Methods"
        direction TB
        
        subgraph "Clustering"
            KM["K-means Clustering"]
            TSet["Training Set Features"] --> KM
            KM --> CModel["Cluster Model"]
            IF["Input Features"] --> CM["Cluster Matching"]
            CModel --> CM
            CM --> CFeat["Clustered Features"]
        end
        
        subgraph "Feature Retrieval"
            TFeat["Training Features"] --> Index["Feature Index"]
            InFeat["Input Features"] --> Retrieval["Feature Retrieval"]
            Index --> Retrieval
            Retrieval --> RFeat["Retrieved Features"]
        end
        
        NF["Normal Features"] --- Mixer["Feature Mixer"]
        CFeat --- Mixer
        RFeat --- Mixer
        
        Mixer --> Final["Final Features"]
        CR["Cluster/Retrieval Ratio"] --> Mixer
    end
```

These approaches provide a balance between "sounding like the target voice" and "having clear pronunciation."

Sources: [README.md:412-445]()

### Speaker Mixing

Speaker mixing enables creating new voices by combining multiple trained voices:

#### Static Speaker Mixing

Combines multiple speaker models into one through parameter mixing:

```mermaid
flowchart LR
    M1["Model 1 Parameters"] --> Mix["Parameter Mixing"]
    M2["Model 2 Parameters"] --> Mix
    M3["Model 3 Parameters"] --> Mix
    
    Mix --> NewModel["Mixed Speaker Model"]
    
    Ratios["Mixing Ratios"] --> Mix
    Mode["Mixing Mode\n(Convex/Linear)"] --> Mix
```

Sources: [README.md:456-487]()

#### Dynamic Speaker Mixing

Allows time-varying speaker characteristics within a single conversion:

```mermaid
flowchart LR
    subgraph "Dynamic Speaker Mixing"
        Timeline["Time-based Mixing Track"]
        SpeakerA["Speaker A Parameters"]
        SpeakerB["Speaker B Parameters"]
        SpeakerC["Speaker C Parameters"]
        
        Timeline --> Mixer["Dynamic Mixer"]
        SpeakerA --> Mixer
        SpeakerB --> Mixer
        SpeakerC --> Mixer
        
        Mixer --> Output["Time-varying Voice"]
    end
```

Sources: [README.md:480-492]()

## Component Interactions

The following diagram illustrates how the major components interact during inference:

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        Input["Input Audio"] --> Preprocess["Preprocessing\n(Resampling, Normalization)"]
        Preprocess --> Features["Feature Extraction"]
        
        subgraph "Feature Extraction"
            Speech["Speech Encoder\n(ContentVec/HubertSoft/etc)"]
            F0["F0 Extraction\n(RMVPE/Crepe/PM/etc)"]
        end
        
        Features --> Model["SynthesizerTrn Model"]
        SpkEmb["Speaker Embedding"] --> Model
        
        Model --> Enhancement["Optional Enhancement"]
        
        subgraph "Enhancement Options"
            NSF["NSF-HiFiGAN"]
            Diffusion["Shallow Diffusion"]
        end
        
        Enhancement --> Output["Converted Audio"]
    end
```

The modularity of so-vits-svc allows for selecting different components at each stage according to specific requirements and use cases.

Sources: [README.md:360-401]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [inference/infer_tool.py](inference/infer_tool.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive overview of the so-vits-svc system architecture. It explains the core components, their interactions, and the data flow throughout the voice conversion process. For information about installation, see [Installation](#2), and for training details, see [Training](#4).

## High-Level System Overview

so-vits-svc is a singing voice conversion system that transforms the vocal characteristics of an audio clip while preserving the original pitch, rhythm, and content. The system uses a combination of speech encoders, pitch predictors, neural networks, and audio enhancement techniques to achieve high-quality voice conversion.

```mermaid
flowchart TD
    subgraph "Input Processing"
        RawAudio["Raw Audio Input"] --> Preprocess["Preprocessing"]
        Preprocess --> FeatureExtraction["Feature Extraction"]
    end
    
    subgraph "Core Conversion"
        FeatureExtraction --> ContentEncoder["Speech Encoder"]
        FeatureExtraction --> F0Predictor["F0 Predictor"]
        FeatureExtraction --> VolumeExtractor["Volume Extraction"]
        
        ContentEncoder --> |"Content Embeddings"| SVCModel["SynthesizerTrn Model"]
        F0Predictor --> |"Pitch Information"| SVCModel
        VolumeExtractor --> |"Loudness"| SVCModel
        SpeakerID["Speaker Embedding"] --> SVCModel
    end
    
    subgraph "Post-Processing"
        SVCModel --> RawOutput["Raw Converted Audio"]
        RawOutput --> Enhancement["Optional Enhancements"]
        Enhancement --> NSFHiFiGAN["NSF HiFiGAN"]
        Enhancement --> ShallowDiffusion["Shallow Diffusion"]
        NSFHiFiGAN --> OutputAudio["Final Output Audio"]
        ShallowDiffusion --> OutputAudio
    end
```

Sources: [inference/infer_tool.py:117-341](inference/infer_tool.py), [README.md:45-49](README.md)

## Core Components

The system consists of several modular components that can be configured and swapped based on user preferences and requirements.

### Speech Encoders

Speech encoders extract content features from the input audio, capturing the linguistic and phonetic information while discarding speaker-specific characteristics.

```mermaid
graph LR
    Audio["Input Audio"] --> Encoder["Speech Encoder"]
    Encoder --> ContentVec768["ContentVec 768L12"]
    Encoder --> ContentVec256["ContentVec 256L9"]
    Encoder --> HubertSoft["HubertSoft"]
    Encoder --> WhisperPPG["Whisper-PPG"]
    Encoder --> CNHubert["CNHubertLarge"]
    Encoder --> DPHubert["DPHubert"]
    Encoder --> WavLM["WavLMBase+"]
```

The speech encoder is loaded using the `get_speech_encoder` function which instantiates the appropriate encoder based on the configuration.

Sources: [utils.py:111-153](utils.py), [README.md:85-141](README.md)

### F0 Predictors

F0 predictors extract pitch information from the input audio, which is preserved during voice conversion to maintain the original melody.

```mermaid
graph LR
    Audio["Input Audio"] --> F0Pred["F0 Predictor"]
    F0Pred --> Crepe["CREPE"]
    F0Pred --> PM["Parselmouth (PM)"]
    F0Pred --> Dio["DIO"]
    F0Pred --> Harvest["Harvest"]
    F0Pred --> RMVPE["RMVPE"]
    F0Pred --> FCPE["FCPE"]
```

The F0 predictor is initialized in the `get_unit_f0` method of the `Svc` class and uses the `get_f0_predictor` function to create the appropriate predictor.

Sources: [utils.py:88-109](utils.py), [inference/infer_tool.py:204-254](inference/infer_tool.py), [README.md:314-329](README.md)

### Core Model: SynthesizerTrn

The SynthesizerTrn model is the heart of the system, responsible for converting the extracted content features to the target voice using a conditional variational autoencoder architecture with adversarial learning.

```mermaid
classDiagram
    class SynthesizerTrn {
        +forward()
        +infer()
        +EnableCharacterMix()
    }
    
    class TextEncoder {
        +forward()
    }
    
    class PosteriorEncoder {
        +forward()
    }
    
    class ResidualCouplingBlock {
        +forward()
        +reverse()
    }
    
    class Generator {
        +forward()
    }
    
    class DiscriminatorP {
        +forward()
    }
    
    SynthesizerTrn *-- TextEncoder: Content Encoding
    SynthesizerTrn *-- PosteriorEncoder: Posterior Encoding
    SynthesizerTrn *-- ResidualCouplingBlock: Flow
    SynthesizerTrn *-- Generator: Decoder
    SynthesizerTrn -- DiscriminatorP: Adversarial Training
```

The SynthesizerTrn model is initialized in the `load_model` method of the `Svc` class and processes the input features during the `infer` method.

Sources: [inference/infer_tool.py:189-202](inference/infer_tool.py), [README.md:45-49](README.md)

### Enhancement Options

The system provides several options for enhancing the quality of the converted audio:

1. **NSF HiFiGAN**: Neural source-filter HiFiGAN vocoder for improved audio quality
2. **Shallow Diffusion**: Reduces artifacts using a diffusion model
3. **Cluster-based Timbre Leakage Control**: Reduces timbre leakage between source and target voices
4. **Feature Retrieval**: Alternative to clustering for reducing timbre leakage with clearer articulation

```mermaid
graph TD
    SVCOutput["SVC Model Output"] --> EnhancementChoice{"Enhancement Choice"}
    
    EnhancementChoice -->|"Option 1"| NSFHiFiGAN["NSF HiFiGAN Enhancer"]
    EnhancementChoice -->|"Option 2"| ShallowDiff["Shallow Diffusion"]
    EnhancementChoice -->|"Optional Add-on"| TimbreControl{"Timbre Control"}
    
    TimbreControl -->|"Option A"| Clustering["Cluster-based Control"]
    TimbreControl -->|"Option B"| FeatureRetrieval["Feature Retrieval"]
    
    NSFHiFiGAN --> OutputAudio["Final Audio"]
    ShallowDiff --> OutputAudio
    Clustering --> OutputAudio
    FeatureRetrieval --> OutputAudio
```

These enhancement options are configured during the initialization of the `Svc` class and applied during the inference process.

Sources: [inference/infer_tool.py:117-141](inference/infer_tool.py), [README.md:146-187](README.md)

## Voice Conversion Process

The voice conversion process in so-vits-svc follows a structured pipeline from input audio to the final converted output:

```mermaid
sequenceDiagram
    participant User
    participant Svc as Svc Class
    participant AudioProc as Audio Processor
    participant Features as Feature Extractors
    participant Model as SynthesizerTrn
    participant Enhancer as Audio Enhancers

    User->>Svc: infer(speaker, tran, raw_path, ...)
    Svc->>AudioProc: Load and resample audio
    AudioProc-->>Svc: Processed audio
    
    alt Speaker Mixing Enabled
        Svc->>Features: Extract features without clustering
        Features-->>Svc: Content features, F0, UV
        Note over Svc: Process with speaker mix tensor
    else Normal Processing
        Svc->>Features: get_unit_f0(wav, tran, cluster_infer_ratio, speaker, ...)
        Features->>Features: Extract F0 using selected predictor
        Features->>Features: Process audio with Hubert model
        
        alt Clustering or Feature Retrieval Enabled
            Features->>Features: Apply clustering or feature retrieval
        end
        
        Features-->>Svc: Content features, F0, UV
    end
    
    Svc->>Model: infer(c, f0, g=sid, uv=uv, ...)
    Model-->>Svc: Raw converted audio
    
    alt Shallow Diffusion Enabled
        Svc->>Enhancer: Apply diffusion model
        Enhancer-->>Svc: Enhanced audio
    else NSF HiFiGAN Enhancement Enabled
        Svc->>Enhancer: Apply NSF HiFiGAN enhancer
        Enhancer-->>Svc: Enhanced audio
    end
    
    alt Loudness Envelope Adjustment
        Svc->>Svc: Adjust loudness envelope
    end
    
    Svc-->>User: Converted audio, length, frames
```

The inference process is handled by the `infer` method in the `Svc` class. It takes various parameters such as speaker ID, pitch transposition, input audio path, and enhancement options.

Sources: [inference/infer_tool.py:256-340](inference/infer_tool.py)

## Data Flow Diagram

This diagram illustrates the data transformation across the system, from raw audio input to the final converted output:

```mermaid
flowchart LR
    subgraph "Input Processing"
        raw["Raw Audio (WAV)"] -->|"Resample"| resampled["44.1kHz Mono Audio"]
        resampled -->|"Feature Extraction"| features["Audio Features"]
    end
    
    subgraph "Feature Processing"
        features --> hubert["Hubert Embeddings"]
        features --> f0["F0 (Pitch Information)"]
        features --> vol["Volume Information"]
        
        hubert -->|"Optional"| cluster["Cluster/Feature Retrieval"]
        cluster --> processed_hubert["Processed Content Features"]
        hubert --> processed_hubert
    end
    
    subgraph "Model Inference"
        processed_hubert --> model["SynthesizerTrn"]
        f0 --> model
        vol --> model
        spk["Speaker Embedding"] --> model
        
        model --> raw_output["Raw Converted Audio"]
    end
    
    subgraph "Post-Processing"
        raw_output -->|"Optional"| enhance["Audio Enhancement"]
        enhance --> nsf["NSF HiFiGAN"]
        enhance --> diffusion["Shallow Diffusion"]
        
        nsf --> final["Final Converted Audio"]
        diffusion --> final
        raw_output --> final
    end
```

Sources: [inference/infer_tool.py:117-341](inference/infer_tool.py), [README.md:193-226](README.md)

## Batch Processing and Real-Time Conversion

so-vits-svc supports both batch processing and real-time conversion of audio files:

### Batch Processing

The `slice_inference` method in the `Svc` class handles batch processing of audio files by:

1. Cutting the audio into manageable segments using a slicer
2. Processing each segment individually
3. Applying cross-fading at segment boundaries to ensure smooth transitions
4. Concatenating the processed segments to form the final output

Sources: [inference/infer_tool.py:356-496](inference/infer_tool.py)

### Real-Time Conversion

The `RealTimeVC` class provides real-time voice conversion capabilities by:

1. Processing audio chunks as they become available
2. Maintaining state between chunks to ensure continuity
3. Applying cross-fading between consecutive chunks to avoid artifacts

Sources: [inference/infer_tool.py:498-546](inference/infer_tool.py)

## Extension Points

so-vits-svc has been designed with extensibility in mind, providing several points for extending functionality:

1. **Modular Components**: Speech encoders, F0 predictors, and enhancers can be swapped
2. **Voice Mixing**: Supports both static and dynamic voice mixing
3. **Custom Enhancements**: Additional post-processing can be added
4. **ONNX Export**: Models can be exported to ONNX for deployment in different environments

Sources: [README.md:457-503](README.md)

## Component Relationships

This diagram shows the relationships between the major code components in the system:

```mermaid
graph TD
    subgraph "User Interface"
        infer_main["inference_main.py"]
        webui["webUI.py"]
    end
    
    subgraph "Core Engine"
        svc_class["Svc Class"]
        synth_trn["SynthesizerTrn"]
    end
    
    subgraph "Feature Processing"
        speech_encoders["Speech Encoders"]
        f0_predictors["F0 Predictors"]
        volume_extractor["Volume Extractor"]
    end
    
    subgraph "Enhancement"
        nsf_hifigan["NSF HiFiGAN"]
        diffusion_model["Diffusion Model"]
        cluster_model["Cluster Model"]
        feature_retrieval["Feature Retrieval"]
    end
    
    infer_main --> svc_class
    webui --> svc_class
    
    svc_class --> speech_encoders
    svc_class --> f0_predictors
    svc_class --> volume_extractor
    svc_class --> synth_trn
    
    svc_class --> nsf_hifigan
    svc_class --> diffusion_model
    svc_class --> cluster_model
    svc_class --> feature_retrieval
    
    speech_encoders --> synth_trn
    f0_predictors --> synth_trn
    volume_extractor --> synth_trn
```

Sources: [inference/infer_tool.py:117-141](inference/infer_tool.py), [utils.py:88-153](utils.py)

## Summary

The so-vits-svc system architecture is built around a modular design that allows for flexibility in component selection and configuration. The core SynthesizerTrn model transforms content features extracted from the input audio while preserving pitch information, and various enhancement options can be applied to improve the quality of the converted audio.

The system supports different use cases through batch processing and real-time conversion capabilities, and provides extension points for customization and integration with other systems.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [requirements.txt](requirements.txt)
- [requirements_onnx_encoder.txt](requirements_onnx_encoder.txt)
- [requirements_win.txt](requirements_win.txt)
- [resample.py](resample.py)
- [train_index.py](train_index.py)

</details>



This guide provides step-by-step instructions for setting up the so-vits-svc environment. So-vits-svc is a singing voice conversion system that requires specific dependencies and pre-trained models to function properly. For information about how to prepare your dataset after installation, see [Data Preparation](#3).

## Environment Requirements

so-vits-svc has been tested and confirmed to work stably with Python 3.8.9. The system requires a CUDA-compatible GPU for training, although inference can be run on CPU with significant performance penalties.

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 4 cores | 8+ cores |
| RAM | 8 GB | 16+ GB |
| GPU | 4 GB VRAM | 8+ GB VRAM |
| Storage | 10 GB | 50+ GB |

Sources: [README.md:75-78]()

## Installation Process Overview

```mermaid
flowchart TD
    subgraph "Installation Process"
        Setup["Set up Python Environment"] --> Deps["Install Dependencies"]
        Deps --> Models["Download Pre-trained Models"]
        Models --> Verify["Verify Installation"]
    end
```

## Setting Up the Python Environment

1. **Install Python 3.8.9**
   
   Download and install Python 3.8.9 from the [official Python website](https://www.python.org/downloads/release/python-389/) or use a Python version manager.

2. **Create a Virtual Environment (Recommended)**

   ```bash
   python -m venv svc-env
   ```

3. **Activate the Virtual Environment**

   - Windows:
     ```bash
     svc-env\Scripts\activate
     ```
   - Linux/macOS:
     ```bash
     source svc-env/bin/activate
     ```

## Installing Dependencies

The project has different requirements files for different platforms:

### Standard Installation (Linux/macOS)

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-31]()

### Windows-specific Installation

```bash
pip install -r requirements_win.txt
```

Sources: [requirements_win.txt:1-34]()

### ONNX Encoder Installation (Optional)

If you plan to use ONNX encoders:

```bash
pip install -r requirements_onnx_encoder.txt
```

Sources: [requirements_onnx_encoder.txt:1-29]()

## Directory Structure

After installation, create the following directory structure for the project:

```mermaid
flowchart TD
    Root["Project Root"] --> Configs["configs/"]
    Root --> Pretrain["pretrain/"]
    Root --> Dataset["dataset_raw/"]
    Root --> Logs["logs/44k/"]
    Root --> Raw["raw/"]
    
    Pretrain --> SpeechEnc["Speech Encoders"]
    Pretrain --> NSF["nsf_hifigan/"]
    Pretrain --> F0Pred["F0 Predictors"]
    
    Logs --> G["G_0.pth (Optional)"]
    Logs --> D["D_0.pth (Optional)"]
    Logs --> Diff["diffusion/model_0.pt (Optional)"]
```

Sources: [README.md:82-155]()

## Downloading Pre-trained Models

The system requires several pre-trained models. Download and place them in the appropriate directories as described below.

### Required: Speech Encoder

You must choose one of the following speech encoders:

#### 1. ContentVec (Recommended)

Download one of these models:
- [checkpoint_best_legacy_500.pt](https://ibm.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr) (Original)
- [hubert_base.pt](https://huggingface.co/lj1995/VoiceConversionWebUI/resolve/main/hubert_base.pt) (Smaller alternative, rename to checkpoint_best_legacy_500.pt)

Place in: `pretrain/` directory

#### 2. HubertSoft

- [hubert-soft-0d54a1f4.pt](https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt)

Place in: `pretrain/` directory

#### 3. Whisper-PPG

- [medium.pt](https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt) for `whisper-ppg`
- [large-v2.pt](https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt) for `whisper-ppg-large`

Place in: `pretrain/` directory

#### 4. CNHubert Large

- [chinese-hubert-large-fairseq-ckpt.pt](https://huggingface.co/TencentGameMate/chinese-hubert-large/resolve/main/chinese-hubert-large-fairseq-ckpt.pt)

Place in: `pretrain/` directory

#### 5. DPHubert

- [DPHuBERT-sp0.75.pth](https://huggingface.co/pyf98/DPHuBERT/resolve/main/DPHuBERT-sp0.75.pth)

Place in: `pretrain/` directory

#### 6. WavLM

- [WavLM-Base+.pt](https://valle.blob.core.windows.net/share/wavlm/WavLM-Base+.pt?sv=2020-08-04&st=2023-03-01T07%3A51%3A05Z&se=2033-03-02T07%3A51%3A00Z&sr=c&sp=rl&sig=QJXmSJG9DbMKf48UDIU1MfzIro8HQOf3sqlNXiflY1I%3D)

Place in: `pretrain/` directory

#### 7. OnnxHubert/ContentVec

- Download models from [MoeSS-SUBModel](https://huggingface.co/NaruseMioShirakana/MoeSS-SUBModel/tree/main)

Place in: `pretrain/` directory

Sources: [README.md:82-142]()

### Optional (Strongly Recommended): Base Models

- Pre-trained model files: `G_0.pth` `D_0.pth`
  - Place them in the `logs/44k` directory

- Diffusion model pre-training file: `model_0.pt`
  - Place it in the `logs/44k/diffusion` directory

Sources: [README.md:144-155]()

### Optional: Additional Components

#### NSF-HIFIGAN (Required for enhancer or shallow diffusion)

- [nsf_hifigan_20221211.zip](https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip)
  - Unzip and place the four files under the `pretrain/nsf_hifigan` directory

#### RMVPE (F0 Predictor)

- [rmvpe.zip](https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip)
  - Extract and rename `model.pt` to `rmvpe.pt`
  - Place in the `pretrain/` directory

#### FCPE (F0 Predictor)

- [fcpe.pt](https://huggingface.co/datasets/ylzz1997/rmvpe_pretrain_model/resolve/main/fcpe.pt)
  - Place in the `pretrain/` directory

Sources: [README.md:159-194]()

## Complete Installation Command Reference

Here's a summary of all the necessary commands to set up the environment:

```bash
# Create and activate virtual environment
python -m venv svc-env
source svc-env/bin/activate  # Linux/macOS
# OR
svc-env\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt  # Linux/macOS
# OR
pip install -r requirements_win.txt  # Windows

# Create necessary directories
mkdir -p pretrain/nsf_hifigan logs/44k/diffusion dataset_raw raw configs

# Download ContentVec model (example)
wget -P pretrain/ https://huggingface.co/lj1995/VoiceConversionWebUI/resolve/main/hubert_base.pt -O pretrain/checkpoint_best_legacy_500.pt

# Download NSF-HIFIGAN (optional)
wget -P pretrain/ https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip
unzip -od pretrain/nsf_hifigan pretrain/nsf_hifigan_20221211.zip
```

## Google Colab Setup

so-vits-svc provides a Google Colab notebook for easy setup in a cloud environment:

1. Open the [so-vits-svc Colab notebook](https://colab.research.google.com/github/svc-develop-team/so-vits-svc/blob/4.1-Stable/sovits4_for_colab.ipynb)
2. Follow the instructions in the notebook to set up the environment
3. The notebook will guide you through downloading pre-trained models and configuring the system

Sources: [README.md:8-8]()

## Verifying Installation

After completing the installation, verify it by running:

```bash
python resample.py --help
```

You should see the help message for the resample.py script, which is one of the preprocessing tools.

Sources: [resample.py:89-98]()

## Common Installation Issues

### CUDA Compatibility

If you encounter CUDA errors, ensure your PyTorch installation matches your CUDA version:

```bash
# For CUDA 11.7
pip install torch==1.13.1+cu117 torchaudio==0.13.1 --extra-index-url https://download.pytorch.org/whl/cu117

# For CUDA 11.8
pip install torch==1.13.1+cu118 torchaudio==0.13.1 --extra-index-url https://download.pytorch.org/whl/cu118
```

### Import Errors

If you encounter import errors for specific modules, install them individually:

```bash
pip install module_name
```

### Permission Issues

When downloading pre-trained models, you might encounter permission issues. Run your terminal or command prompt with administrator privileges or use the `--user` flag with pip.

```bash
pip install --user -r requirements.txt
```

## Library Dependencies Explained

The following diagram illustrates the key dependencies and their roles in the so-vits-svc system:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        PyTorch["PyTorch/Torchaudio"] --> |"Neural network framework"| NeuralModels["SVC Models"]
        FFmpeg["ffmpeg-python"] --> |"Audio processing"| AudioProcessing["Audio Processing"]
        Fairseq["fairseq==0.12.2"] --> |"Contains HuBERT/ContentVec"| SpeechEncoders["Speech Encoders"]
        Librosa["librosa==0.9.1"] --> |"Audio feature extraction"| FeatureExtraction["Feature Extraction"]
        
        PyWorld["pyworld"] --> |"F0 extraction"| F0Extraction["F0 Extraction"]
        TorchCrepe["torchcrepe"] --> |"F0 extraction"| F0Extraction
        PraatParselmouth["praat-parselmouth"] --> |"F0 extraction"| F0Extraction
        
        Onnx["onnx/onnxruntime"] --> |"Model export/inference"| ModelExport["Model Export"]
        
        EdgeTTS["edge_tts"] --> |"Text-to-Speech for WebUI"| WebInterface["Web Interface"]
        Gradio["gradio>=3.7.0"] --> |"Web UI framework"| WebInterface
    end
```

Sources: [requirements.txt:1-31](), [requirements_win.txt:1-34]()

## Software Component Architecture

```mermaid
flowchart LR
    subgraph "Installation Components"
        PyEnv["Python Environment"] --> Dependencies["Python Dependencies"]
        Dependencies --> PretrainedModels["Pre-trained Models"]
        
        PretrainedModels --> SpeechEncoder["Speech Encoder
        (ContentVec/HubertSoft/etc.)"]
        
        PretrainedModels --> |"Optional"| F0Predictor["F0 Predictor
        (RMVPE/FCPE/etc.)"]
        
        PretrainedModels --> |"Optional"| Vocoder["Vocoder
        (NSF-HIFIGAN)"]
        
        PretrainedModels --> |"Optional"| BaseModels["Base Models
        (G_0.pth/D_0.pth)"]
        
        PretrainedModels --> |"Optional"| DiffusionModel["Diffusion Model
        (model_0.pt)"]
    end
```

Sources: [README.md:82-194]()

## Next Steps

After completing the installation, you're ready to proceed with:

1. [Data Preparation](#3) - Preparing your audio dataset for training
2. [Training](#4) - Training your custom voice conversion model
3. [Inference](#5) - Converting voices using your trained model

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.gitignore](.gitignore)
- [.ruff.toml](.ruff.toml)
- [logs/44k/diffusion/put_diffusion_pretrained_model_here](logs/44k/diffusion/put_diffusion_pretrained_model_here)
- [requirements.txt](requirements.txt)
- [requirements_onnx_encoder.txt](requirements_onnx_encoder.txt)
- [requirements_win.txt](requirements_win.txt)
- [resample.py](resample.py)
- [train_index.py](train_index.py)
- [trained/put_trained_checkpoints_here](trained/put_trained_checkpoints_here)

</details>



This page provides detailed instructions for setting up the Python environment and installing dependencies necessary for the so-vits-svc (Singing Voice Conversion) system. For Google Colab-specific setup instructions, please refer to [Google Colab Setup](#2.2).

## Overview

```mermaid
flowchart TD
    Start["Start Setup"] --> Python["1. Create Python Environment"]
    Python --> Clone["2. Clone Repository"]
    Clone --> Install["3. Install Dependencies"]
    Install --> Download["4. Download Required Models"]
    Download --> Configure["5. Configure System"]
    Configure --> Verify["6. Verify Installation"]
    Verify --> Ready["Setup Complete"]
```

Sources: [requirements.txt](), [requirements_win.txt]()

## System Requirements

```mermaid
flowchart LR
    subgraph "System Requirements"
        Python["Python 3.8/3.9"] --> SoVitsSVC["so-vits-svc"]
        CUDA["CUDA Toolkit"] --> SoVitsSVC
        FFmpeg["FFmpeg"] --> SoVitsSVC
        GPU["NVIDIA GPU"] --> SoVitsSVC
    end
```

- **Python**: Version 3.8 or 3.9 recommended for compatibility
- **CUDA**: Required for GPU acceleration (essential for training)
- **FFmpeg**: Required for audio processing
- **Hardware**: 
  - CPU: Modern multi-core processor
  - RAM: 16GB+ recommended for training
  - GPU: NVIDIA GPU with at least 4GB VRAM for training
  - Storage: At least 10GB free space for code, models, and datasets

Sources: [requirements.txt](), [requirements_win.txt]()

## Python Environment Setup

You can set up the Python environment using either conda (recommended) or venv:

### Using Conda

```bash
# Create a new environment
conda create -n sovits python=3.8
# Activate the environment
conda activate sovits
```

### Using venv

```bash
# Create a new environment
python -m venv sovits_env
# Activate on Linux/Mac
source sovits_env/bin/activate
# Activate on Windows
sovits_env\Scripts\activate
```

Sources: [requirements.txt](), [requirements_win.txt]()

## Repository Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/svc-develop-team/so-vits-svc.git
cd so-vits-svc
```

## Installing Dependencies

The project provides different requirement files for different operating systems and use cases:

```mermaid
flowchart TD
    subgraph "Dependency Files"
        requirements["requirements.txt"] 
        requirementsWin["requirements_win.txt"]
        requirementsOnnx["requirements_onnx_encoder.txt"]
    end
    
    requirements --> |"Linux/MacOS"| install["pip install -r [file]"]
    requirementsWin --> |"Windows"| install
    requirementsOnnx --> |"ONNX Support"| install
    
    install --> Torch["torch, torchaudio"]
    install --> Audio["librosa, pyworld, SoundFile"]
    install --> ML["fairseq, tensorboard"]
    install --> F0["torchcrepe, praat-parselmouth"]
    install --> UI["Flask, gradio"]
    install --> Util["tqdm, rich, loguru"]
```

### For Linux/macOS:

```bash
pip install -r requirements.txt
```

### For Windows:

```bash
pip install -r requirements_win.txt
```

### For ONNX Support (optional):

```bash
pip install -r requirements_onnx_encoder.txt
```

Sources: [requirements.txt](), [requirements_win.txt](), [requirements_onnx_encoder.txt]()

## Key Dependencies

The following table lists the key dependencies and their purposes:

| Category | Packages | Purpose |
|----------|----------|---------|
| Core ML | torch, torchaudio | PyTorch framework and audio utilities |
| | tensorboard, tensorboardX | Training visualization |
| Audio Processing | librosa==0.9.1 | Audio feature extraction |
| | pyworld | F0 extraction (DIO, Harvest) |
| | scipy, SoundFile | Audio file handling |
| Feature Extraction | fairseq==0.12.2 | Required for Hubert models |
| | torchcrepe | CREPE-based F0 extraction |
| | praat-parselmouth | Praat-based F0 extraction |
| UI | Flask, Flask_Cors | Web server for inference API |
| | gradio>=3.7.0 | Web UI for inference |
| Optimization | onnx, onnxsim, onnxoptimizer | ONNX model export and optimization |
| Utilities | tqdm, rich, loguru | Progress bars and logging |
| | pyyaml, pynvml | Configuration and GPU monitoring |
| TTS Integration | edge_tts, transformers | Text-to-speech capabilities |

Sources: [requirements.txt](), [requirements_win.txt](), [requirements_onnx_encoder.txt]()

## Directory Structure Setup

Create the necessary directory structure for the project:

```mermaid
flowchart TD
    SoVitsSVC["so-vits-svc/"] --> Configs["configs/
    (Configuration Files)"]
    
    SoVitsSVC --> Dataset["dataset/
    (Processed Audio)"]
    Dataset --> Dataset44k["44k/
    (44.1kHz Audio)"]
    
    SoVitsSVC --> DatasetRaw["dataset_raw/
    (Raw Audio Files)"]
    
    SoVitsSVC --> Filelists["filelists/
    (train.txt, val.txt)"]
    
    SoVitsSVC --> Hubert["hubert/
    (hubert-soft-0d54a1f4.pt)"]
    
    SoVitsSVC --> Logs["logs/
    (Training Logs)"]
    Logs --> Logs44k["44k/"]
    Logs44k --> LogsDiffusion["diffusion/
    (Diffusion Models)"]
    
    SoVitsSVC --> Pretrain["pretrain/
    (Pretrained Models)"]
    
    SoVitsSVC --> Trained["trained/
    (Final Models)"]
```

Create the required directories:

```bash
mkdir -p configs
mkdir -p dataset/44k
mkdir -p dataset_raw
mkdir -p filelists
mkdir -p hubert
mkdir -p logs/44k/diffusion
mkdir -p pretrain
mkdir -p trained
```

Sources: [.gitignore](), [trained/put_trained_checkpoints_here](), [logs/44k/diffusion/put_diffusion_pretrained_model_here]()

## Downloading Required Models

### Hubert Model

The Hubert model is essential for content vector extraction:

```bash
# Download using wget (Linux/macOS)
wget -P hubert/ https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt

# For Windows: Download manually and place in the hubert/ directory
# URL: https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt
```

## Configuration Setup

Copy the example configuration:

```bash
# If config_example.json exists in the repo
cp configs/config_example.json configs/config.json

# Otherwise create a new config.json with appropriate settings
```

Key configuration parameters include:
- Speaker identity mappings
- Training parameters (batch size, learning rate)
- Model architecture settings
- Audio processing parameters

## Audio Preprocessing Tools

The system includes tools for audio preprocessing, which you'll use after setting up the environment:

```mermaid
flowchart LR
    Raw["Raw Audio Files
    (dataset_raw/)"] --> ResamplePy["resample.py
    process()"] 
    ResamplePy --> Processed["Processed Audio
    (dataset/44k/)"]
    
    subgraph "Key Processing Steps"
        Load["load_wav()"] --> Trim["trim_wav()"]
        Trim --> Normalize["normalize_peak()"]
        Normalize --> Resample["resample_wav()"]
        Resample --> Save["save_wav_to_path()"]
    end
```

Sources: [resample.py]()

## Verifying Installation

To verify your installation is correct:

### Check Python Dependencies

```bash
# Verify torch and CUDA
python -c "import torch; print(f'PyTorch version: {torch.__version__}, CUDA available: {torch.cuda.is_available()}')"

# Verify audio libraries
python -c "import librosa, pyworld, soundfile; print('Audio libraries loaded successfully')"

# Verify fairseq (for Hubert)
python -c "import fairseq; print('fairseq loaded successfully')"
```

### Verify Directory Structure

Ensure all required directories are created and the Hubert model is downloaded.

## Troubleshooting Common Issues

### CUDA-Related Issues

If you encounter CUDA errors:

1. Verify CUDA installation: `nvidia-smi`
2. Check PyTorch CUDA compatibility: `python -c "import torch; print(torch.cuda.is_available())"`
3. Ensure PyTorch was installed with the correct CUDA version

### Import Errors

For module import errors:

1. Verify all dependencies are installed: `pip list | grep <package-name>`
2. Reinstall problematic packages
3. Check for version conflicts

### Version-Specific Dependencies

These packages require specific versions:
- librosa==0.9.1
- fairseq==0.12.2
- numpy==1.23.5 (or 1.23.0 for ONNX)
- scipy==1.10.0 (or 1.7.3 for Windows)

## Next Steps

After completing the environment setup:

1. Proceed to [Data Preparation](#3) for preprocessing your audio data
2. For Google Colab setup, refer to [Google Colab Setup](#2.2)

Sources: [requirements.txt](), [requirements_win.txt](), [.gitignore]()

---

# Page: Google Colab Setup

# Google Colab Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain/meta.py](pretrain/meta.py)
- [sovits4_for_colab.ipynb](sovits4_for_colab.ipynb)

</details>



This document provides detailed instructions for setting up and using so-vits-svc in Google Colab, a cloud-based Jupyter notebook environment that provides free GPU resources. For local installation instructions, see [Environment Setup](#2.1).

The Google Colab setup enables users without specialized hardware to train and run voice conversion models by leveraging cloud GPU resources and integrating with Google Drive for persistent storage.

## Colab Workflow Overview

```mermaid
flowchart TD
    InitEnv["Initialize Environment"] --> MountDrive["Mount Google Drive"]
    MountDrive --> DownloadModels["Download Pretrained Models"]
    DownloadModels --> ProcessData["Preprocess Dataset"]
    ProcessData --> TrainModel["Train Models"]
    TrainModel --> PerformInference["Perform Inference"]
    
    subgraph "GoogleDriveStorage"
    RawAudio["raw/ (Input Audio)"]
    PreprocData["dataset.zip (Preprocessed Data)"]
    ModelCheckpoints["logs/44k/ (Model Checkpoints)"]
    ConvertedAudio["results/ (Converted Audio)"]
    ConfigFiles["configs/ (Configuration Files)"]
    FileLists["filelists/ (Dataset Metadata)"]
    end
    
    RawAudio --> ProcessData
    ProcessData --> PreprocData
    TrainModel --> ModelCheckpoints
    PerformInference --> ConvertedAudio
    ConfigFiles --> TrainModel
    FileLists --> TrainModel
```

Sources: [sovits4_for_colab.ipynb:45-60](), [sovits4_for_colab.ipynb:95-141]()

## Environment Initialization

Before using so-vits-svc in Colab, you need to set up the environment by cloning the repository and installing dependencies.

```mermaid
flowchart LR
    CheckGPU["Check GPU\nnvidia-smi"] --> CloneRepo["Clone Repository\nsvc-develop-team/so-vits-svc"]
    CloneRepo --> InstallDeps["Install Dependencies\nrequirements.txt"]
    InstallDeps --> ColabRestart["Colab Runtime Restart"]
```

1. **Check GPU Availability**: Verify that a GPU is allocated to your Colab session using the `nvidia-smi` command.

2. **Clone Repository**: Clone the so-vits-svc repository from GitHub, specifically the 4.1-Stable branch:
   ```
   git clone https://github.com/svc-develop-team/so-vits-svc -b 4.1-Stable
   ```

3. **Install Dependencies**: Navigate to the cloned directory and install required Python packages:
   ```
   pip install --upgrade pip setuptools
   pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu118
   ```

4. **Runtime Restart**: The Colab runtime automatically restarts after installing dependencies to ensure all libraries are properly loaded.

Sources: [sovits4_for_colab.ipynb:52-84]()

## Google Drive Integration

Since Colab sessions are ephemeral (they reset when disconnected), Google Drive integration is crucial for persistent storage of datasets, configurations, and trained models.

```mermaid
flowchart TD
    subgraph "GoogleDriveStructure"
    GDRoot["sovits4data/"]
    GDRoot --> GDRaw["raw/"]
    GDRoot --> GDResults["results/"]
    GDRoot --> GDFilelists["filelists/"]
    GDRoot --> GDConfigs["configs/"]
    GDRoot --> GDLogs["logs/44k/"]
    end
    
    subgraph "ColabEnvironment"
    CERoot["so-vits-svc/"]
    CERoot --> CERaw["raw/"]
    CERoot --> CEResults["results/"]
    CERoot --> CEFilelists["filelists/"]
    CERoot --> CEConfigs["configs/"]
    CERoot --> CELogs["logs/44k/"]
    end
    
    GDRaw --> |"Symbolic Link"| CERaw
    GDResults --> |"Symbolic Link"| CEResults
    GDFilelists --> |"Symbolic Link"| CEFilelists
    GDConfigs --> |"Symbolic Link"| CEConfigs
    GDLogs --> |"Symbolic Link"| CELogs
```

The notebook creates a directory structure in Google Drive and establishes symbolic links to the Colab environment:

| Directory | Purpose | Storage Option |
|-----------|---------|----------------|
| `raw/` | Input audio files for conversion | `sync_raw_and_results` |
| `results/` | Output converted audio files | `sync_raw_and_results` |
| `filelists/` | Dataset metadata and training splits | `sync_configs_and_logs` |
| `configs/` | Configuration files (JSON) | `sync_configs_and_logs` |
| `logs/44k/` | Model checkpoints | `sync_configs_and_logs` |

These directories are created in your Google Drive at the path specified by the `sovits_data_dir` variable (default: `/content/drive/MyDrive/sovits4data/`).

Sources: [sovits4_for_colab.ipynb:95-141]()

## Pretrained Models

The notebook facilitates downloading pretrained models that serve as starting points for training or for direct inference use.

```mermaid
flowchart TD
    DownloadPretrained["Download Pretrained Models"] --> MainModels["Main SVC Models"]
    DownloadPretrained --> DiffusionModel["Diffusion Model"]
    
    MainModels --> G0["G_0.pth\nSynthesizerTrn Generator"]
    MainModels --> D0["D_0.pth\nMultiPeriodDiscriminator"]
    
    DiffusionModel --> DiffModel["model_0.pt\nDiffusion Model"]
    
    G0 --> LogsDir["logs/44k/"]
    D0 --> LogsDir
    DiffModel --> DiffDir["logs/44k/diffusion/"]
```

The available pretrained models are:

| Model | Purpose | Default Location |
|-------|---------|------------------|
| Generator (`G_0.pth`) | Main voice synthesis model | `logs/44k/G_0.pth` |
| Discriminator (`D_0.pth`) | Used during training | `logs/44k/D_0.pth` |
| Diffusion Model (`model_0.pt`) | Optional model for quality enhancement | `logs/44k/diffusion/model_0.pt` |

The URLs for these models are defined in the notebook and are retrieved based on the speech encoder configuration using functions in `pretrain/meta.py`.

Sources: [sovits4_for_colab.ipynb:144-183](), [pretrain/meta.py:1-40]()

## Dataset Preprocessing

Before training, raw audio data must be preprocessed to extract necessary features.

```mermaid
flowchart TD
    RawAudio["Raw Audio Files"] --> UploadData["Upload ZIP to Google Drive"]
    UploadData --> Unzip["Unzip to dataset_raw/"]
    Unzip --> Resample["resample.py\n(44.1kHz, mono)"]
    Resample --> GenerateFilelists["preprocess_flist_config.py\n(Generate filelists, config.json)"]
    GenerateFilelists --> DownloadEncoder["Download Speech Encoder\n(from pretrain/meta.py URLs)"]
    DownloadEncoder --> ExtractFeatures["preprocess_hubert_f0.py\n(Extract embeddings and F0)"]
    ExtractFeatures --> SavePreprocessed["Save dataset.zip to Google Drive"]
```

The preprocessing workflow involves:

1. **Dataset Structure**: Your raw dataset should be organized in speaker folders:
   ```
   speaker/
   ├── audio1.wav
   ├── audio2.wav
   └── ...
   ```

2. **Upload Data**: Upload your dataset as a ZIP file to Google Drive. The notebook helps unzip it to the `dataset_raw/` directory.

3. **Resample Audio**: Convert all audio files to 44.1kHz and mono format using `resample.py`.

4. **Generate Filelists and Config**: Create dataset metadata and configuration files using `preprocess_flist_config.py`:
   - Select speech encoder (`vec768l12`, `vec256l9`, `hubertsoft`, etc.)
   - Optionally enable volume augmentation

5. **Extract Features**: Process audio to extract content embeddings and F0 using `preprocess_hubert_f0.py`:
   - Select F0 predictor (`crepe`, `pm`, `dio`, `harvest`, `rmvpe`, or `fcpe`)
   - Optionally enable diffusion model preparation

6. **Save Preprocessed Data**: The processed dataset is compressed and saved to Google Drive for reuse in future sessions.

Sources: [sovits4_for_colab.ipynb:230-368]()

## Training Models

After preprocessing, you can train the main voice conversion model and optional auxiliary models.

```mermaid
flowchart TD
    PreprocessedData["Preprocessed Dataset"] --> ConfigFile["config.json"]
    
    ConfigFile --> TrainMain["train.py\n(Main SVC Model)"]
    ConfigFile --> TrainCluster["train_cluster.py\n(Cluster Model)"]
    ConfigFile --> TrainIndex["train_index.py\n(Feature Index)"]
    ConfigFile --> TrainDiffusion["train_diff.py\n(Diffusion Model)"]
    
    TrainMain --> MainCheckpoints["G_*.pth, D_*.pth"]
    TrainCluster --> ClusterModel["kmeans_*.pt"]
    TrainIndex --> IndexFiles["*.index"]
    TrainDiffusion --> DiffCheckpoints["model_*.pt"]
    
    MainCheckpoints --> CheckpointDir["logs/44k/"]
    ClusterModel --> CheckpointDir
    IndexFiles --> CheckpointDir
    DiffCheckpoints --> DiffDir["logs/44k/diffusion/"]
```

The training process includes:

1. **Main Model Training** (`train.py`):
   - Uses the configuration from `config.json`
   - Produces generator and discriminator checkpoints
   - Allows TensorBoard monitoring

2. **Optional Models**:
   - **Cluster Model** (`train_cluster.py`): For timbre leakage control
   - **Index Model** (`train_index.py`): For feature retrieval
   - **Diffusion Model** (`train_diff.py`): For improved audio quality via shallow diffusion

All trained models are automatically saved to the Google Drive directories via the symbolic links established earlier.

Sources: [sovits4_for_colab.ipynb:405-512]()

## Inference (Voice Conversion)

After training (or using pretrained models), you can perform voice conversion.

```mermaid
flowchart TD
    InputAudio["Input Audio"] --> UploadInput["Upload to Colab/Drive"]
    UploadInput --> RunInference["inference_main.py"]
    RunInference --> ConvertedAudio["Converted Audio"]
    ConvertedAudio --> DownloadResults["Download Results"]
    
    subgraph "InferenceParameters"
    TrainedModel["Model (G_*.pth)"]
    Speaker["Target Speaker ID"]
    F0Method["F0 Predictor"]
    PitchShift["Transpose Value"]
    ClusterRatio["Cluster Infer Ratio"]
    Enhancement["NSF-HiFiGAN Enhancement"]
    end
    
    InferenceParameters --> RunInference
```

The inference process involves:

1. **Upload Input Audio**: Upload the source audio file using the notebook's upload utility or directly to the Google Drive `raw/` folder.

2. **Configure Inference Parameters**:

   | Parameter | Description | Example Value |
   |-----------|-------------|---------------|
   | `wav_filename` | Source audio filename | `YourWAVFile.wav` |
   | `model_filename` | Model checkpoint to use | `G_210000.pth` |
   | `speaker` | Target speaker identity | `YourSpeaker` |
   | `trans` | Pitch transposition in semitones | `0` |
   | `cluster_infer_ratio` | Timbre leakage control ratio (0-1) | `0` |
   | `f0_predictor` | F0 extraction method | `crepe` |
   | `auto_predict_f0` | Whether to predict F0 automatically | `False` |
   | `enhance` | Apply HiFiGAN enhancement | `False` |

3. **Run Inference**: Execute inference with `inference_main.py` using the configured parameters.

4. **Download Results**: The converted audio is saved to the `results/` directory and can be downloaded directly from the notebook.

Sources: [sovits4_for_colab.ipynb:542-678]()

## Keeping Colab Alive During Long Processes

Google Colab sessions disconnect after periods of inactivity (typically 30-90 minutes). For long training sessions, the notebook provides a JavaScript snippet that can be run in your browser's developer console to periodically interact with the Colab interface and prevent disconnection.

```javascript
const ping = () => {
  const btn = document.querySelector("colab-connect-button");
  const inner_btn = btn.shadowRoot.querySelector("#connect");
  if (inner_btn) {
    inner_btn.click();
    console.log("Clicked on connect button");
  } else {
    console.log("connect button not found");
  }

  const nextTime = 50000 + Math.random() * 10000;
  setTimeout(ping, nextTime);
};

ping();
```

Sources: [sovits4_for_colab.ipynb:517-540]()

## Common Issues and Troubleshooting

When using so-vits-svc in Google Colab, you may encounter these common issues:

1. **GPU Memory Limitations**: Colab's free tier provides GPUs with limited memory (typically ~12-16GB). If you encounter out-of-memory errors:
   - Reduce batch size in configuration files
   - Process smaller audio files
   - Split long training sessions into multiple sessions

2. **Session Time Limits**: Colab sessions have maximum runtimes (usually ~12 hours):
   - Save checkpoints frequently
   - Use Google Drive integration to persist data
   - Resume training from checkpoints in new sessions

3. **File Path Issues**: Ensure correct paths are used in your Google Drive structure.

4. **Missing Pretrained Models**: Verify all required models are downloaded correctly and placed in the appropriate directories.

For additional information on specific components of the so-vits-svc system, refer to the related documentation pages.

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [preprocess_hubert_f0.py](preprocess_hubert_f0.py)
- [train_diff.py](train_diff.py)

</details>



This document provides a comprehensive guide to preparing audio data for training in the so-vits-svc framework. Data preparation is a critical step that directly impacts the quality of the resulting voice conversion model. This page walks through organizing your dataset, processing audio files, and extracting the necessary features for training.

For information about the actual training process, see [Training](#4).

## Dataset Structure Requirements

The so-vits-svc system requires a specific directory structure for your raw dataset. Place your audio files in the `dataset_raw` directory following this structure:

```
dataset_raw
├───speaker0
│   ├───xxx1-xxx1.wav
│   ├───...
│   └───Lxx-0xx8.wav
└───speaker1
    ├───xx2-0xxx2.wav
    ├───...
    └───xxx7-xxx007.wav
```

You can customize the speaker folders with any names, but each speaker's audio files must be in a separate subdirectory.

Important requirements:
- File type must be WAV format
- No specific naming convention is required (e.g., sequential numbering like `000001.wav` is valid)

Example of a custom named folder:
```
dataset_raw
└───customSpeakerName
    ├───1.wav
    ├───recording2.wav
    └───25788785-20221210-200143-856_01_(Vocals)_0_0.wav
```

Sources: [README.md:192-221]()

## Preprocessing Pipeline

The preprocessing workflow consists of the following sequential steps:

```mermaid
flowchart TD
    RawAudio["Raw Audio Files"] --> Slice["1. Audio Slicing"]
    Slice --> Resample["2. Resample to 44.1kHz & Convert to Mono"]
    Resample --> SplitConfig["3. Split Dataset & Generate Configs"]
    SplitConfig --> FeatureExtraction["4. Extract Features (HuBERT, F0, etc.)"]
    FeatureExtraction --> ProcessedData["Processed Dataset Ready for Training"]
```

### 1. Audio Slicing

Before beginning the preprocessing steps, you should slice long audio files into shorter segments to prevent memory issues during training and preprocessing.

**Recommended settings:**
- Slice audio to **5-15 seconds** segments
- For spoken audio, default settings usually work well
- For singing audio, adjust the "Minimum Interval" to around 100 or 50ms

**Tools for slicing:**
- [audio-slicer-GUI](https://github.com/flutydeer/audio-slicer) (Graphical interface)
- [audio-slicer-CLI](https://github.com/openvpi/audio-slicer) (Command line interface)

After slicing, manually remove any segments that are excessively long or too short.

> **Note:** If you're using the Whisper-ppg encoder for training, audio clips must be shorter than 30 seconds.

Sources: [README.md:221-232]()

### 2. Resampling and Audio Normalization

After slicing the audio, the next step is to resample all audio files to 44.1kHz and convert them to mono channel. This is handled by the `resample.py` script.

```bash
python resample.py
```

#### Loudness Normalization

By default, the script performs loudness normalization to 0dB. This can sometimes cause audio quality issues or distortion. For professional audio processing:

- Consider using professional audio software like Adobe Audition for loudness matching
- If you've already normalized your audio with other tools, use the `--skip_loudnorm` parameter:

```bash
python resample.py --skip_loudnorm
```

Sources: [README.md:233-246]()

### 3. Dataset Splitting and Configuration Generation

The next step automatically splits your dataset into training and validation sets, and generates necessary configuration files for the training process.

```bash
python preprocess_flist_config.py --speech_encoder vec768l12
```

#### Speech Encoder Options

The `--speech_encoder` parameter determines which speech encoder will be used. Available options:

```
vec768l12      (default)
vec256l9
hubertsoft
whisper-ppg
cnhubertlarge
dphubert
whisper-ppg-large
wavlmbase+
```

#### Loudness Embedding

To enable loudness embedding, which makes the trained model match the loudness of the input source:

```bash
python preprocess_flist_config.py --speech_encoder vec768l12 --vol_aug
```

Without this flag, the model will match the loudness of the training set instead.

#### Configuration File Adjustments

After this step, you can modify parameters in the generated `config.json` and `diffusion.yaml` files:

**config.json parameters:**
- `keep_ckpts`: Number of previous model checkpoints to keep during training (default: 3, set to 0 to keep all)
- `all_in_mem`: Load all dataset to RAM (enable only if your system memory is much larger than your dataset)
- `batch_size`: Amount of data loaded to GPU per training step (adjust based on GPU memory)
- `vocoder_name`: Select a vocoder (default: "nsf-hifigan")

**diffusion.yaml parameters (if using diffusion model):**
- `cache_all_data`: Similar to `all_in_mem`, loads all data to RAM
- `duration`: Audio slice duration during training (must be less than minimum audio length in training set)
- `batch_size`: Amount of data loaded to GPU per training step
- `timesteps`: Total number of steps in the diffusion model (default: 1000)
- `k_step_max`: Maximum diffusion steps to train (set to 0 to train the entire diffusion model)

Sources: [README.md:247-310]()

### 4. Feature Extraction

The final preprocessing step extracts features needed for training, including HuBERT embeddings, fundamental frequency (F0), spectrograms, and optionally volume information.

```bash
python preprocess_hubert_f0.py --f0_predictor dio
```

#### F0 Predictor Options

The `--f0_predictor` parameter specifies which algorithm to use for extracting pitch information:

```
crepe       (recommended for noisy datasets)
dio
pm          (ParaMeter)
harvest
rmvpe       (default)
fcpe        (Fast Context-based Pitch Estimator)
```

#### Optional Diffusion Model Preparation

If you plan to use shallow diffusion, add the `--use_diff` parameter:

```bash
python preprocess_hubert_f0.py --f0_predictor dio --use_diff
```

#### Accelerating Feature Extraction

For large datasets, you can speed up processing by using multiple CPU cores:

```bash
python preprocess_hubert_f0.py --f0_predictor dio --num_processes 8
```

Sources: [README.md:312-346](), [preprocess_hubert_f0.py:1-173]()

## Feature Extraction Process Details

The feature extraction process extracts several types of features for each audio file:

```mermaid
graph LR
    subgraph "Input Audio Processing"
        WAV["Input WAV File"] --> SR["Resample to 44.1kHz"]
        SR --> Norm["Audio Normalization"]
        Norm --> Split["Chunking/Splitting"]
    end
    
    subgraph "Feature Extraction"
        Split --> HuBERT["HuBERT Embedding (.soft.pt)"]
        Split --> F0["F0 Extraction (.f0.npy)"]
        Split --> Spec["Spectrogram (.spec.pt)"]
        Split --> Vol["Volume Extraction (.vol.npy)"]
        
        HuBERT --- SpeechEnc["Speech Encoder\n(ContentVec/HubertSoft/etc)"]
        F0 --- F0Pred["F0 Predictor\n(RMVPE/DIO/PM/etc)"]
    end
    
    subgraph "Optional Diffusion Features"
        Split --> |"--use_diff"| MelSpec["Mel-Spectrogram (.mel.npy)"]
        Split --> |"--use_diff"| AugMel["Augmented Mel (.aug_mel.npy)"]
        Split --> |"--use_diff"| AugVol["Augmented Volume (.aug_vol.npy)"]
    end
```

### Feature Files Generated

For each audio file, the following feature files are generated:

| File Extension | Description | Required For |
|----------------|-------------|-------------|
| `.soft.pt` | HuBERT/ContentVec speech encoder embeddings | Main model |
| `.f0.npy` | Fundamental frequency (pitch) and unvoiced information | Main model |
| `.spec.pt` | Spectrogram | Main model |
| `.vol.npy` | Volume information | Main model (if using loudness embedding) |
| `.mel.npy` | Mel-spectrogram | Diffusion model (optional) |
| `.aug_mel.npy` | Augmented mel-spectrogram with pitch shift | Diffusion model (optional) |
| `.aug_vol.npy` | Augmented volume information | Diffusion model (optional) |

The feature extraction process is automatically parallelized across multiple CPU cores if specified with the `--num_processes` parameter, and GPU acceleration is used when available.

Sources: [preprocess_hubert_f0.py:31-104]()

## Data Flow

The complete data preparation pipeline transforms raw audio files into a structured dataset with extracted features:

```mermaid
flowchart TD
    subgraph "Initial Setup"
        RawAudio["Raw Audio Files"] --> Slice["Manual Audio Slicing"]
        Slice --> DatasetRaw["dataset_raw/speaker folders"]
    end
    
    subgraph "Preprocessing"
        DatasetRaw --> |"resample.py"| Resampled["Resampled 44.1kHz Mono WAVs"]
        Resampled --> |"preprocess_flist_config.py"| Split["Train/Validation Split"]
        Split --> |"preprocess_hubert_f0.py"| Features["Extracted Features"]
    end
    
    subgraph "Configuration"
        Split --> |"generates"| ConfigJSON["config.json"]
        Split --> |"generates"| Filelists["train.txt/val.txt"]
        Features --> |"optional diffusion"| DiffusionYAML["diffusion.yaml"]
    end
    
    subgraph "Output"
        Features --> ProcessedData["Processed Dataset"]
        ConfigJSON --> TrainReady["Ready for Training"]
        Filelists --> TrainReady
    end
```

After completing all preprocessing steps, the `dataset_raw` folder can be deleted, as all the necessary processed data is now in the `dataset` directory.

Sources: [README.md:346]()

## Required Models for Preprocessing

Depending on your chosen configuration, you'll need to download specific pre-trained models for feature extraction:

### Speech Encoders

| Encoder | Required Model | Download Link | Placement |
|---------|----------------|--------------|-----------|
| ContentVec | `checkpoint_best_legacy_500.pt` | [link](https://ibm.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr) | `pretrain` directory |
| HubertSoft | `hubert-soft-0d54a1f4.pt` | [link](https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt) | `pretrain` directory |
| Whisper-ppg | `medium.pt` | [link](https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt) | `pretrain` directory |
| Whisper-ppg-large | `large-v2.pt` | [link](https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt) | `pretrain` directory |
| CNHubertLarge | `chinese-hubert-large-fairseq-ckpt.pt` | [link](https://huggingface.co/TencentGameMate/chinese-hubert-large/resolve/main/chinese-hubert-large-fairseq-ckpt.pt) | `pretrain` directory |
| DPHubert | `DPHuBERT-sp0.75.pth` | [link](https://huggingface.co/pyf98/DPHuBERT/resolve/main/DPHuBERT-sp0.75.pth) | `pretrain` directory |
| WavLMBase+ | `WavLM-Base+.pt` | [link](https://valle.blob.core.windows.net/share/wavlm/WavLM-Base+.pt?sv=2020-08-04&st=2023-03-01T07%3A51%3A05Z&se=2033-03-02T07%3A51%3A00Z&sr=c&sp=rl&sig=QJXmSJG9DbMKf48UDIU1MfzIro8HQOf3sqlNXiflY1I%3D) | `pretrain` directory |

### F0 Predictors

| Predictor | Required Model | Download Link | Placement |
|-----------|----------------|--------------|-----------|
| RMVPE | `rmvpe.pt` | [link](https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip) (extract and rename model.pt to rmvpe.pt) | `pretrain` directory |
| FCPE | `fcpe.pt` | [link](https://huggingface.co/datasets/ylzz1997/rmvpe_pretrain_model/resolve/main/fcpe.pt) | `pretrain` directory |

### Diffusion Model (Optional)

If using the diffusion model, you'll need the NSF-HIFIGAN vocoder:

| Component | Required Files | Download Link | Placement |
|-----------|----------------|--------------|-----------|
| NSF-HIFIGAN | Multiple files from `nsf_hifigan_20221211.zip` | [link](https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip) | Extract to `pretrain/nsf_hifigan` directory |

Sources: [README.md:80-194]()

## Troubleshooting

### Common Issues

1. **Memory Issues During Processing**:
   - Ensure audio files are properly sliced to 5-15 seconds
   - Reduce batch size in configuration files
   - Process files in smaller batches

2. **Audio Quality Problems**:
   - For issues with loudness normalization, use external audio software and skip the built-in normalization
   - If audio sounds distorted after normalization, try `--skip_loudnorm`

3. **Whisper-ppg Encoder Limitations**:
   - When using Whisper-ppg, ensure all audio clips are shorter than 30 seconds

4. **F0 Prediction Problems**:
   - For noisy datasets, use the `crepe` F0 predictor instead of the default
   - For singing voice, ensure appropriate F0 predictor selection

5. **Slow Processing**:
   - Increase the number of processes with `--num_processes`
   - Enable GPU acceleration when possible

Sources: [README.md:221-232](), [README.md:234-246](), [README.md:338-346]()

## Next Steps

After completing the data preparation process, you're ready to start training your voice conversion model. For detailed information on the training process, see [Training](#4).

---

# Page: Audio Preprocessing

# Audio Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [requirements.txt](requirements.txt)
- [requirements_onnx_encoder.txt](requirements_onnx_encoder.txt)
- [requirements_win.txt](requirements_win.txt)
- [resample.py](resample.py)
- [train_index.py](train_index.py)

</details>



This page provides detailed instructions for preparing audio data for training in the So-VITS-SVC system. Audio preprocessing is the first step in the data preparation pipeline, focusing on transforming raw audio files into a standardized format suitable for feature extraction. For information about extracting features from preprocessed audio, see [Feature Extraction](#3.2).

## Overview of Audio Preprocessing

Audio preprocessing in So-VITS-SVC involves converting raw audio files into a standardized format with consistent sample rate, channel count, and appropriate duration. Proper preprocessing ensures quality training data, which is essential for developing high-performance voice conversion models.

```mermaid
flowchart LR
    A["Raw Audio Files"] --> B["Audio Slicing"]
    B --> C["Resampling (44.1kHz)"]
    C --> D["Mono Conversion"]
    D --> E["Silence Trimming"]
    E --> F["Peak Normalization"]
    F --> G["Loudness Normalization\n(Optional)"]
    G --> H["Preprocessed Audio Files"]
```

Sources: [resample.py:1-99](). [README.md:221-246]().

## Data Organization

Before preprocessing, organize your data in the following structure to ensure proper speaker identification:

```
dataset_raw
├───speaker0
│   ├───xxx1-xxx1.wav
│   ├───...
│   └───Lxx-0xx8.wav
└───speaker1
    ├───xx2-0xxx2.wav
    ├───...
    └───xxx7-xxx007.wav
```

Each speaker should have their own directory within the `dataset_raw` folder. You can use any naming convention for both the speaker directories and audio files, though all audio files must be in WAV format.

Sources: [README.md:192-221]().

## Step 1: Audio Slicing

Before resampling, it's recommended to slice long audio files into shorter segments to avoid memory issues during training and preprocessing.

### Why Slicing is Important

- Prevents GPU memory overflow during training
- Ensures consistent audio segment lengths
- Improves training efficiency and stability
- Helps remove lengthy silences or irrelevant portions

### Recommended Segment Duration

- **Optimal length**: 5-15 seconds
- **Maximum length**: If using Whisper-PPG encoder, all clips must be shorter than 30 seconds

### Slicing Tools

So-VITS-SVC doesn't include a built-in slicer. Use one of these recommended external tools:

- [Audio Slicer GUI](https://github.com/flutydeer/audio-slicer) - User-friendly interface
- [Audio Slicer CLI](https://github.com/openvpi/audio-slicer) - Command-line version

### Slicing Parameters

When using the audio slicing tools, the key parameter to adjust is:

- **Minimum Interval**: 
  - For spoken audio: Use default value
  - For singing audio: Set to ~100 or even ~50

After slicing, manually remove any audio clips that are too short or too long.

Sources: [README.md:221-235]().

## Step 2: Resampling and Normalization

After slicing your audio files, use the `resample.py` script to:
1. Resample audio to 44.1kHz
2. Convert to mono channel
3. Trim silence
4. Normalize audio levels

### How to Run the Script

```bash
python resample.py
```

### Script Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--sr2` | 44100 | Target sampling rate (Hz) |
| `--in_dir` | ./dataset_raw | Path to source directory |
| `--out_dir2` | ./dataset/44k | Path to output directory |
| `--skip_loudnorm` | False | Skip loudness normalization |

### Example Usage

Basic usage:
```bash
python resample.py
```

Skip loudness normalization (recommended if using external audio software):
```bash
python resample.py --skip_loudnorm
```

Sources: [resample.py:89-95](). [README.md:237-246]().

## Technical Details of Resampling Process

The `resample.py` script performs the following operations on each audio file:

```mermaid
flowchart TD
    A["load_wav()"] --> B["trim_wav()"]
    B --> C["normalize_peak()"]
    C --> D["resample_wav()"]
    D --> E{"skip_loudnorm?"}
    E -->|"Yes"| G["save_wav_to_path()"]
    E -->|"No"| F["Apply Loudness Normalization"]
    F --> G
```

### Function Breakdown

1. **Loading**: `load_wav()` loads the audio file using librosa
   
2. **Trimming**: `trim_wav()` removes silence from the beginning and end of the audio
   
3. **Peak Normalization**: `normalize_peak()` ensures the audio doesn't exceed a threshold (prevents clipping)
   
4. **Resampling**: `resample_wav()` converts the audio to the target sample rate (44.1kHz by default)
   
5. **Loudness Normalization** (Optional): Normalizes the loudness to 0dB (this can affect audio quality)
   
6. **Saving**: `save_wav_to_path()` saves the processed audio as a 16-bit WAV file

Sources: [resample.py:13-58]().

## Loudness Normalization Considerations

While the script includes built-in loudness normalization, there are important considerations:

- The default loudness matching is to 0dB, which can potentially reduce audio quality
- The Python loudness normalization package (pyloudnorm) doesn't limit the level, which can cause clipping

For professional production:
- Consider using specialized audio software like Adobe Audition for loudness matching
- If using external software for loudness matching, add the `--skip_loudnorm` parameter when running `resample.py`

Sources: [README.md:240-246]().

## Performance Optimization

The resampling script uses parallel processing to improve performance:

- Automatically detects the optimal number of CPU cores to use
- Creates a process pool for concurrent file processing
- Shows a progress bar during processing

On systems with many CPU cores, the script will use up to 30 cores, or (CPU count - 2) on systems with 4-60 cores.

Sources: [resample.py:76-85]().

## Output

After running the script:

- Processed audio files will be saved in the output directory (default: `./dataset/44k`)
- The directory structure will mirror the input directory, maintaining the speaker organization
- Each file will be resampled to 44.1kHz, mono, with normalized levels

## Next Steps

After completing audio preprocessing:

1. Continue to [Feature Extraction](#3.2) to extract Hubert embeddings, F0, and other features
2. Then proceed to [Dataset Configuration](#3.3) to prepare the dataset for training

Sources: [README.md:307-334]().

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [preprocess_flist_config.py](preprocess_flist_config.py)
- [preprocess_hubert_f0.py](preprocess_hubert_f0.py)
- [train_diff.py](train_diff.py)
- [vencoder/WhisperPPG.py](vencoder/WhisperPPG.py)

</details>



## Purpose and Scope

This document explains the feature extraction process in so-vits-svc, a critical preprocessing step that transforms raw audio data into features usable by the voice conversion models. Feature extraction creates the content representations, pitch information, spectrograms, and volume data needed for training and inference. For information about preparing your audio files before feature extraction, see [Audio Preprocessing](#3.1).

```mermaid
flowchart TD
    subgraph "Feature Extraction Pipeline"
        input["Raw Audio (.wav)"] --> hubert["Speech Encoder Extraction"]
        input --> f0["F0 Extraction"]
        input --> spec["Spectrogram Generation"]
        input --> vol["Volume Extraction"]
        input --> mel["Mel-spectrogram Generation (Optional)"]
        
        hubert --> soft["Content Features (.soft.pt)"]
        f0 --> f0_file[".f0.npy Files"]
        spec --> spec_file[".spec.pt Files"]
        vol --> vol_file[".vol.npy Files"]
        mel --> mel_file[".mel.npy/.aug_mel.npy Files"]
    end
```

Sources: [preprocess_hubert_f0.py:30-103]()

## Overview of Extracted Features

The so-vits-svc system extracts several types of features from audio files:

| Feature Type | File Extension | Purpose | Optional? |
|-------------|----------------|---------|-----------|
| Content Features | `.soft.pt` | Speaker-independent content representation | Required |
| F0 (Pitch) | `.f0.npy` | Fundamental frequency information | Required |
| Spectrogram | `.spec.pt` | Time-frequency representation | Required |
| Volume | `.vol.npy` | Amplitude/volume envelope | Optional (required for vol_embedding) |
| Mel-spectrogram | `.mel.npy` | Mel-scaled spectrogram for diffusion model | Optional (required for diffusion) |

Sources: [preprocess_hubert_f0.py:30-103]()

## Running Feature Extraction

Feature extraction is performed by running the `preprocess_hubert_f0.py` script, which supports parallel processing for efficiency:

```
python preprocess_hubert_f0.py --in_dir "dataset/44k" --f0_predictor "rmvpe" --num_processes 8
```

Key arguments:
- `--in_dir`: Directory containing preprocessed WAV files
- `--f0_predictor`: F0 extraction algorithm (rmvpe, crepe, pm, dio, harvest, fcpe)
- `--num_processes`: Number of parallel processes (recommended to match CPU cores)
- `--use_diff`: Enable extraction of features needed for diffusion models
- `--device`: Specify processing device (cpu, cuda:0, etc.)

Sources: [preprocess_hubert_f0.py:130-172]()

## Feature Extraction Components

### 1. Speech Content Features

```mermaid
flowchart LR
    subgraph "Speech Encoder Options"
        direction LR
        ctvec768["ContentVec (vec768l12)"] 
        ctvec256["ContentVec (vec256l9)"]
        hsoft["HubertSoft"]
        whisper["Whisper-PPG"]
        whisperl["Whisper-PPG-Large"]
        cnhubert["CNHubertLarge"]
        dphubert["DPHubert"]
        wavlm["WavLMBase+"]
    end
    
    audio["16kHz Audio"] --> resampling["Resample if needed"]
    resampling --> encoder["Selected Speech Encoder"]
    encoder --> embeddings["Content Embeddings (.soft.pt)"]
    
    ctvec768 & ctvec256 & hsoft & whisper & whisperl & cnhubert & dphubert & wavlm -.-> encoder
```

The speech encoder extracts speaker-independent phonetic content from the audio:

1. The audio is resampled to 16kHz (the input rate for most speech encoders)
2. Content features are extracted using the selected encoder model
3. The resulting embeddings (`.soft.pt`) represent the linguistic content 

Speech encoders vary in dimension size:
- 256-dim: `vec256l9`, `hubertsoft`
- 768-dim: `vec768l12`, `dphubert`, `wavlmbase+`
- 1024-dim: `whisper-ppg`, `cnhubertlarge`
- 1280-dim: `whisper-ppg-large`

Sources: [preprocess_hubert_f0.py:31-40](), [preprocess_flist_config.py:96-107](), [vencoder/WhisperPPG.py:8-31]()

### 2. F0 Extraction

```mermaid
flowchart LR
    subgraph "F0 Prediction Methods"
        direction LR
        crepe["CREPE"]
        pm["Parselmouth (PM)"]
        dio["DIO"]
        harvest["Harvest"]
        rmvpe["RMVPE (Default)"]
        fcpe["FCPE"]
    end
    
    audio["44.1kHz Audio"] --> f0_predictor["F0 Predictor"]
    f0_predictor --> f0["F0 Sequence"]
    f0_predictor --> uv["Unvoiced Mask"]
    f0 & uv --> f0file[".f0.npy File"]
    
    crepe & pm & dio & harvest & rmvpe & fcpe -.-> f0_predictor
```

F0 (fundamental frequency) extraction captures the pitch information:

1. F0 is extracted using one of several available algorithms
2. An unvoiced/voiced mask is also produced
3. Both F0 and unvoiced mask are saved in a single `.f0.npy` file

The system provides multiple F0 extractors with different quality/speed tradeoffs:
- RMVPE (default): High accuracy, moderate speed
- CREPE: High accuracy, slow
- Parselmouth (PM): Fast, less accurate
- DIO: Fast, less accurate
- Harvest: Moderate accuracy and speed
- FCPE: Fast, good accuracy

Sources: [preprocess_hubert_f0.py:42-48]()

### 3. Spectrogram Generation

The system generates spectrograms from the audio using short-time Fourier transform (STFT):

1. Audio is normalized
2. STFT is applied with parameters defined in the config file:
   - Filter length
   - Hop length
   - Window length
3. The resulting spectrogram is saved as a `.spec.pt` file

The spectrogram represents the time-frequency distribution of the audio signal and is essential for the voice conversion model.

Sources: [preprocess_hubert_f0.py:51-75]()

### 4. Volume Extraction

```mermaid
flowchart LR
    audio["Audio Waveform"] --> volume_extractor["Volume_Extractor"]
    volume_extractor --> volume[".vol.npy File"]
    
    config["vol_embedding=True"] -.-> volume_extraction
    
    subgraph volume_extraction["Volume Extraction Process"]
        calculate["Calculate RMS Energy"] --> normalize["Per-Frame Volume"]
    end
```

Volume extraction captures the amplitude envelope of the audio:

1. RMS energy is calculated for each frame using the same hop length as other features
2. Volume information is saved as a `.vol.npy` file

Volume extraction is required when volume embedding is enabled in the config (`vol_embedding=True`).

Sources: [preprocess_hubert_f0.py:77-82]()

### 5. Mel-Spectrogram Generation (Optional)

Mel-spectrograms are extracted when training with the diffusion model:

1. Regular mel-spectrograms are extracted and saved as `.mel.npy`
2. Augmented mel-spectrograms with random volume and pitch shifts are generated:
   - Random volume shift applied to the audio
   - Random pitch shift (±5 semitones)
   - Augmented mel-spectrograms saved as `.aug_mel.npy`
   - Augmented volume information saved as `.aug_vol.npy`

Mel-spectrograms provide a perceptually relevant representation of the audio spectrum and are used by the diffusion model for enhanced audio quality.

Sources: [preprocess_hubert_f0.py:84-103]()

## Parallel Processing Implementation

```mermaid
flowchart TD
    subgraph "Parallel Feature Extraction"
        main["Main Process"] --> split["Split File List"]
        split --> |chunk 1| proc1["Process 1"]
        split --> |chunk 2| proc2["Process 2"]
        split --> |chunk N| procN["Process N"]
        
        proc1 & proc2 & procN --> |process_batch| files["Process Individual Files"]
        files --> |process_one| extract["Extract Features"]
        
        extract --> content["Content Features"]
        extract --> f0["F0 Features"]
        extract --> spec["Spectrograms"]
        extract --> vol["Volume (Optional)"]
        extract --> mel["Mel-specs (Optional)"]
    end
```

The feature extraction is implemented with parallel processing for efficiency:

1. The list of audio files is split into chunks
2. Each chunk is processed by a separate process
3. Each process loads its own speech encoder model
4. Features are extracted for each file in the chunk

This parallel implementation significantly speeds up processing, especially when multiple CPU cores are available.

Sources: [preprocess_hubert_f0.py:106-128]()

## Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Feature Extraction Data Flow"
        raw["Raw Audio Dataset"] --> |Preprocessing| processed["Processed Audio"]
        processed --> |Feature Extraction| features["Extracted Features"]
        features --> |Training| model["Voice Conversion Model"]
        
        subgraph "Features"
            content["Content (.soft.pt)"]
            f0["F0 (.f0.npy)"]
            spec["Spectrogram (.spec.pt)"]
            vol["Volume (.vol.npy)"]
            mel["Mel-spectrogram (.mel.npy)"]
        end
        
        features --- content & f0 & spec & vol & mel
    end
```

## Configuration and Integration

After feature extraction, the system needs to generate config files that reflect the dataset properties:

1. Running `preprocess_flist_config.py` creates training and validation file lists
2. It also generates the configuration files with appropriate settings:
   - Speaker IDs mapping
   - Speech encoder dimensions
   - Feature dimensions

The configuration files ensure that the model architecture is compatible with the extracted features.

Sources: [preprocess_flist_config.py:28-119]()

## Troubleshooting

Common issues during feature extraction:

1. **GPU Memory Errors**: If encountering GPU memory issues, try:
   - Using `--device cpu` to force CPU processing
   - Reducing `--num_processes` to decrease memory usage

2. **File Format Errors**: Ensure all audio files:
   - Are proper WAV files with 44.1kHz sampling rate
   - Have at least 0.3 seconds duration
   - Have ASCII characters in filenames

3. **Speech Encoder Errors**: If encountering issues with speech encoders:
   - Verify that the encoder model files are downloaded and in the correct location
   - Try a different encoder if a specific one is causing problems

---

# Page: Dataset Configuration

# Dataset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs_template/config_template.json](configs_template/config_template.json)
- [models.py](models.py)
- [preprocess_flist_config.py](preprocess_flist_config.py)
- [vencoder/WhisperPPG.py](vencoder/WhisperPPG.py)

</details>



This page explains how to configure your dataset for training the so-vits-svc voice conversion model. Proper dataset configuration is a critical step between [Audio Preprocessing](#3.1) and [Feature Extraction](#3.2) that prepares your audio files for training by organizing file lists and generating the necessary configuration files.

## Overview of Dataset Configuration Process

Dataset configuration in so-vits-svc involves three main steps:
1. Organizing preprocessed audio files into a speaker-based directory structure
2. Generating train/validation file lists 
3. Creating configuration files with appropriate parameters for your model

```mermaid
flowchart LR
    RawAudio["Preprocessed Audio Files"] --> DirStructure["Directory Structure Organization"]
    DirStructure --> FileLists["Generate File Lists"]
    FileLists --> ConfigGen["Create Configuration Files"]
    ConfigGen --> Ready["Ready for Feature Extraction & Training"]
    
    subgraph Directory["Speaker Directory Structure"]
        Speaker1["Speaker1 Folder"] --> WAVs1["WAV Files"]
        Speaker2["Speaker2 Folder"] --> WAVs2["WAV Files"]
        SpeakerN["SpeakerN Folder"] --> WAVsN["WAV Files"]
    end
    
    DirStructure --> Directory
```

Sources: [preprocess_flist_config.py:44-69]()

## Directory Structure Requirements

The so-vits-svc model requires a specific directory structure for your dataset. The audio files must be organized by speaker, with each speaker having their own directory:

```
dataset/44k/
├── speaker1/
│   ├── audio1.wav
│   ├── audio2.wav
│   └── ...
├── speaker2/
│   ├── audio1.wav
│   ├── audio2.wav
│   └── ...
└── ...
```

Each speaker directory will be automatically assigned a unique speaker ID (starting from 0) during configuration.

Sources: [preprocess_flist_config.py:44-47]()

## File List Generation

The configuration process creates two important file lists:
- `train.txt`: Contains paths to audio files used for training
- `val.txt`: Contains paths to audio files used for validation

The script automatically selects a small portion of each speaker's audio files for validation (by default, 2 files per speaker) and uses the rest for training.

```mermaid
flowchart TD
    subgraph "File List Generation"
        direction LR
        LoadWAVs["Load WAV Files for Speaker"] --> FilterFiles["Filter Files\n- Must be .wav\n- Duration > 0.3s"]
        FilterFiles --> ShuffleFiles["Shuffle Files"]
        ShuffleFiles --> Split["Split Files\n(First 2 for val, rest for train)"]
        Split --> TrainList["Add to Train List"]
        Split --> ValList["Add to Validation List"]
    end
    
    TrainOutput["Write train.txt"] <-- "Paths to WAV files" --- TrainList
    ValOutput["Write val.txt"] <-- "Paths to WAV files" --- ValList
```

Sources: [preprocess_flist_config.py:60-83]()

## Configuration Files Generation

The configuration process generates two key files:
1. `configs/config.json`: Main configuration for the so-vits-svc model
2. `configs/diffusion.yaml`: Configuration for the optional diffusion model

These files contain all the parameters needed for training the models, including:
- Model architecture parameters
- Training parameters
- Speaker information
- Speech encoder configuration

The configuration templates are located in `configs_template/` and are modified based on your specific dataset and selected options.

```mermaid
flowchart TD
    LoadTemplates["Load Configuration Templates"] --> ProcessSpeakers["Process Speaker Directories"]
    
    ProcessSpeakers --> SpeakerMapping["Create Speaker ID Mapping"]
    SpeakerMapping --> UpdateConfig["Update Configurations\n- Set speaker IDs\n- Set speech encoder\n- Configure dimensions"]
    
    UpdateConfig --> WriteSVCConfig["Write config.json"]
    UpdateConfig --> WriteDiffConfig["Write diffusion.yaml"]
    
    subgraph "Speaker Mapping"
        direction TB
        SpeakerDir["Speaker Directory"] --> SpeakerID["Unique Speaker ID"]
    end
    
    SpeakerMapping --- "Speaker Mapping"
```

Sources: [preprocess_flist_config.py:38-92](), [preprocess_flist_config.py:115-119]()

## Speech Encoder Configuration

The speech encoder is a critical component that affects model structure and performance. The configuration script allows you to select different speech encoders:

| Speech Encoder | Description | Dimension |
|----------------|-------------|-----------|
| vec768l12      | Content vector with 768 dimensions | 768 |
| vec256l9       | Content vector with 256 dimensions | 256 |
| hubertsoft     | HuBERT soft model | 256 |
| whisper-ppg    | Whisper PPG encoder | 1024 |
| cnhubertlarge  | Chinese HuBERT large model | 1024 |
| dphubert       | DP HuBERT model | 768 |
| whisper-ppg-large | Whisper PPG large encoder | 1280 |
| wavlmbase+     | WavLM base+ model | 768 |

When you select a speech encoder, the script automatically configures the appropriate dimensions in the configuration files.

```mermaid
flowchart LR
    SpeechEncoder["--speech_encoder Argument"] --> ConfigUpdate["Update Model Dimensions"]
    
    ConfigUpdate --> Vec768["vec768l12/dphubert/wavlmbase+\n(768 dimensions)"]
    ConfigUpdate --> Vec256["vec256l9/hubertsoft\n(256 dimensions)"]
    ConfigUpdate --> Vec1024["whisper-ppg/cnhubertlarge\n(1024 dimensions)"]
    ConfigUpdate --> Vec1280["whisper-ppg-large\n(1280 dimensions)"]
    
    Vec768 & Vec256 & Vec1024 & Vec1280 --> ModelParams["Update Model Parameters:\n- ssl_dim\n- filter_channels\n- gin_channels"]
```

Sources: [preprocess_flist_config.py:96-107](), [vencoder/WhisperPPG.py:1-32]()

## Running the Configuration Script

The configuration process is executed using the `preprocess_flist_config.py` script with the following command:

```bash
python preprocess_flist_config.py [options]
```

### Command-line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| --train_list | ./filelists/train.txt | Path to output train list file |
| --val_list | ./filelists/val.txt | Path to output validation list file |
| --source_dir | ./dataset/44k | Path to source directory with preprocessed WAV files |
| --speech_encoder | vec768l12 | Choice of speech encoder |
| --vol_aug | (flag) | Whether to use volume embedding and augmentation |
| --tiny | (flag) | Whether to train a "tiny" so-vits-svc model |

Sources: [preprocess_flist_config.py:28-36]()

## Configuration Parameters

The generated `config.json` file contains several important sections:

### Train Section
Contains parameters for the training process, including learning rate, batch size, and training schedule.

### Data Section
Defines parameters for data processing, including sampling rate, mel spectrogram generation, and file paths.

### Model Section
Contains the model architecture parameters, including dimensions, layer counts, and component configurations.

### Speaker Mapping
Maps speaker directory names to numeric IDs for the model to reference.

```mermaid
graph TD
    subgraph "config.json Structure"
        ConfigFile["config.json"] --> TrainSection["train section\n- learning_rate\n- batch_size\n- epochs\n- etc."]
        ConfigFile --> DataSection["data section\n- sampling_rate\n- filter_length\n- mel parameters\n- etc."]
        ConfigFile --> ModelSection["model section\n- dimensions\n- layers\n- kernels\n- etc."]
        ConfigFile --> SpeakerSection["spk section\n- speaker_name: id mapping"]
    end
    
    subgraph "SynthesizerTrn Model"
        ModelClass["SynthesizerTrn class"] --> ModelParams["Model Parameters\n- spec_channels\n- hidden_channels\n- filter_channels\n- etc."]
    end
    
    ModelSection --"Parameters fed to"--> ModelClass
```

Sources: [configs_template/config_template.json:1-79](), [models.py:339-453]()

## Advanced Configuration Options

### Volume Augmentation
Enabling volume augmentation (--vol_aug) activates volume embedding in the model, which can help the model generalize better across different volume levels.

### Tiny Model
For systems with limited resources, you can use the --tiny flag to generate a configuration for a smaller model with reduced dimensions.

### Flow Configuration
The configuration also sets up the flow modules in the model, which can use either ResidualCouplingBlock or TransformerCouplingBlock based on configuration.

Sources: [preprocess_flist_config.py:109-113](), [models.py:15-92]()

## Next Steps

After completing the dataset configuration, you can proceed to [Feature Extraction](#3.2) to extract the features needed for training, followed by [Main Model Training](#4.1).

Remember that the quality of your dataset organization and the appropriateness of your configuration parameters will significantly impact the training process and the final quality of your voice conversion model.

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [data_utils.py](data_utils.py)
- [train.py](train.py)

</details>



This document provides a comprehensive guide to training the so-vits-svc model. It covers the main model training process, as well as optional components like diffusion model training. For information about preparing data before training, see [Data Preparation](#3) and for inference after training, see [Inference](#5).

## Training Overview

The so-vits-svc training process involves training a generative adversarial network (GAN) based on the VITS architecture, where the text input has been replaced with acoustic features extracted from source audio. The system uses a combination of a generator (SynthesizerTrn) and discriminator (MultiPeriodDiscriminator) trained adversarially.

```mermaid
flowchart TD
    subgraph "Training Process"
        PreprocessedData["Preprocessed Dataset\n(HuBERT/ContentVec, F0, Spectrograms)"] --> DataLoader["TextAudioSpeakerLoader"]
        DataLoader --> BatchProcessing["Batch Processing"]
        
        BatchProcessing --> DiscriminatorForward["Discriminator Forward Pass"]
        DiscriminatorForward --> DiscriminatorLoss["Discriminator Loss Calculation"]
        DiscriminatorLoss --> DiscriminatorUpdate["Discriminator Parameter Update"]
        
        BatchProcessing --> GeneratorForward["Generator Forward Pass"]
        GeneratorForward --> GeneratorLoss["Generator Loss Calculation\n(Adversarial, Reconstruction, KL)"]
        GeneratorLoss --> GeneratorUpdate["Generator Parameter Update"]
        
        DiscriminatorUpdate --> ModelCheckpoint
        GeneratorUpdate --> ModelCheckpoint["Model Checkpoint Saving"]
        ModelCheckpoint --> Evaluation["Periodic Evaluation"]
    end
```

Sources: [train.py:25-329]()

## Training Prerequisites

Before starting the training process, ensure you have:

1. Preprocessed your dataset as described in [Data Preparation](#3)
2. Generated the configuration files (`config.json` for main model, `diffusion.yaml` for diffusion model)
3. Pre-trained models (optional but recommended):
   - Base models: `G_0.pth` and `D_0.pth` (place in `logs/44k/`)
   - Diffusion base model: `model_0.pt` (place in `logs/44k/diffusion/` if using diffusion)

### Configuration Parameters

Key training parameters in `config.json`:

| Parameter | Description |
|-----------|-------------|
| `keep_ckpts` | Number of checkpoint models to keep (0 = keep all) |
| `all_in_mem` | Whether to load all data into memory |
| `batch_size` | Batch size for training |
| `fp16_run` | Whether to use mixed precision training |
| `learning_rate` | Initial learning rate |
| `epochs` | Total number of training epochs |
| `c_mel` | Weight for mel-spectrogram loss |
| `c_kl` | Weight for KL divergence loss |

Sources: [README.md:278-286](), [train.py:34-45]()

## Main Model Training

The main SVC model is trained using the `train.py` script. This script handles the training loop, loss computation, optimization, and checkpoint saving.

### Training Command

```bash
python train.py -c configs/config.json -m 44k
```

Sources: [README.md:351-353]()

### Training Architecture

```mermaid
graph TD
    subgraph "Main Model Training"
        Input["Input Data\n- HuBERT/ContentVec Embeddings\n- F0 Contour\n- Spectrograms\n- Speaker ID"] --> SynthesizerTrn["SynthesizerTrn\n(Generator)"]
        
        SynthesizerTrn --> GeneratedAudio["Generated Audio"]
        GeneratedAudio --> Discriminator["MultiPeriodDiscriminator"]
        
        RealAudio["Real Audio"] --> Discriminator
        
        Discriminator --> DiscLoss["Discriminator Loss"]
        SynthesizerTrn --> MelLoss["Mel-Spectrogram Loss"]
        SynthesizerTrn --> KLLoss["KL Divergence Loss"]
        SynthesizerTrn --> F0Loss["F0 Prediction Loss\n(optional)"]
        Discriminator --> FeatureLoss["Feature Matching Loss"]
        Discriminator --> AdvLoss["Adversarial Loss"]
        
        DiscLoss --> DiscOptimizer["Discriminator Optimizer"]
        
        MelLoss & KLLoss & F0Loss & FeatureLoss & AdvLoss --> GenLoss["Generator Total Loss"]
        GenLoss --> GenOptimizer["Generator Optimizer"]
    end
```

Sources: [train.py:134-214](), [modules/losses.py]() (inferred)

### Key Training Components

1. **Model Components**:
   - **Generator** (`SynthesizerTrn`): Converts HuBERT/ContentVec embeddings, F0, and speaker ID into audio
   - **Discriminator** (`MultiPeriodDiscriminator`): Distinguishes between real and generated audio

2. **Optimizer**:
   - AdamW optimizer for both generator and discriminator
   - Learning rate scheduling with optional warmup

3. **Data Processing**:
   - `TextAudioSpeakerLoader`: Handles loading and processing training data
   - Volume augmentation (optional): Adjusts audio volume for data augmentation

4. **Gradient Scaling**:
   - Uses PyTorch's GradScaler for mixed precision training

Sources: [train.py:74-114](), [data_utils.py:18-129]()

## Training Process Details

The training process follows these steps for each epoch:

1. **Batch Processing**:
   - Load a batch of data (HuBERT/ContentVec embeddings, F0, spectrograms, etc.)
   - Move data to GPU

2. **Generator Forward Pass**:
   - Process inputs through the generator to produce synthesized audio
   - Generate mel-spectrograms from the synthesized audio

3. **Discriminator Training**:
   - Compute discriminator outputs for real and synthesized audio
   - Calculate discriminator loss
   - Update discriminator parameters

4. **Generator Training**:
   - Compute discriminator outputs for the synthesized audio
   - Calculate generator losses (adversarial, feature matching, mel, KL, F0)
   - Update generator parameters

5. **Logging and Evaluation**:
   - Periodically log training progress
   - Save model checkpoints
   - Perform evaluation on validation data

```mermaid
sequenceDiagram
    participant Data as DataLoader
    participant G as Generator (SynthesizerTrn)
    participant D as Discriminator (MultiPeriodDiscriminator)
    participant Opt as Optimizers
    
    Data->>G: HuBERT, F0, UV, Spec, Speaker ID
    G->>G: Generate audio (y_hat)
    G->>G: Convert to mel-spectrogram
    
    rect rgb(240, 240, 240)
        Note over D: Discriminator Training
        G-->>D: Generated audio (detached)
        Data-->>D: Real audio
        D->>D: Compute real/fake scores
        D->>Opt: Calculate discriminator loss
        Opt->>D: Update discriminator weights
    end
    
    rect rgb(240, 240, 240)
        Note over G: Generator Training
        G->>D: Generated audio
        Data->>D: Real audio
        D->>G: Feature maps and scores
        G->>G: Calculate losses (mel, KL, feature, adv, F0)
        G->>Opt: Compute total generator loss
        Opt->>G: Update generator weights
    end
    
    G->>G: Every N steps, save checkpoint
    G->>G: Every M steps, evaluate model
```

Sources: [train.py:148-267]()

### Data Flow During Training

The data flow through the system during training involves several stages of transformation:

```mermaid
flowchart TD
    subgraph "Data Processing"
        FilePaths["Dataset File Paths"] --> DataLoader["TextAudioSpeakerLoader"]
        DataLoader --> |"c, f0, spec, y, spk, lengths, uv, volume"| BatchCollate["TextAudioCollate"]
        BatchCollate --> |"Padded Batches"| GPU["Move to GPU"]
    end
    
    subgraph "Generator Forward Pass"
        GPU --> InputFeatures["Input Features\n- Content (c)\n- F0\n- UV (Unvoiced)\n- Speaker ID (g)"]
        InputFeatures --> SynthesizerTrn["SynthesizerTrn.forward()"]
        SynthesizerTrn --> GeneratorOutputs["Generator Outputs\n- y_hat (audio)\n- ids_slice\n- z_mask\n- Internal variables\n- F0 predictions"]
    end
    
    subgraph "Discriminator Forward Pass"
        RealAudio["Real Audio (y)"] --> Discriminator["MultiPeriodDiscriminator"]
        GeneratorOutputs --> |"y_hat"| Discriminator
        Discriminator --> DiscriminatorOutputs["Discriminator Outputs\n- Real/Fake scores\n- Feature maps"]
    end
    
    subgraph "Loss Calculation"
        DiscriminatorOutputs --> DiscLoss["Discriminator Loss"]
        GeneratorOutputs --> |"y_hat_mel"| MelLoss["Mel Spectrogram Loss"]
        GeneratorOutputs --> |"z_p, logs_q, etc."| KLLoss["KL Divergence Loss"]
        DiscriminatorOutputs --> |"Feature maps"| FeatureMatchingLoss["Feature Matching Loss"]
        DiscriminatorOutputs --> |"y_d_hat_g"| GeneratorLoss["Generator Adversarial Loss"]
        GeneratorOutputs --> |"pred_lf0, lf0"| F0Loss["F0 Prediction Loss (optional)"]
        
        MelLoss & KLLoss & FeatureMatchingLoss & GeneratorLoss & F0Loss --> TotalGenLoss["Total Generator Loss"]
    end
    
    subgraph "Optimization"
        DiscLoss --> OptimizerD["Discriminator Optimizer"]
        TotalGenLoss --> OptimizerG["Generator Optimizer"]
        OptimizerD --> WeightsD["Update Discriminator Weights"]
        OptimizerG --> WeightsG["Update Generator Weights"]
    end
```

Sources: [train.py:148-214](), [data_utils.py:131-185]()

### Loss Functions

The training process uses several loss functions:

1. **Discriminator Loss**: Combination of losses for real and generated audio
2. **Generator Adversarial Loss**: Makes the generator produce audio that fools the discriminator
3. **Feature Matching Loss**: Ensures feature similarity between real and generated audio
4. **Mel-Spectrogram Loss**: L1 loss between real and generated mel-spectrograms
5. **KL Divergence Loss**: Regularizes the latent space
6. **F0 Prediction Loss**: MSE loss for automatic F0 prediction (optional)

The total generator loss is a weighted sum of these components:

```
loss_gen_all = loss_gen + loss_fm + loss_mel * c_mel + loss_kl * c_kl + loss_lf0
```

Sources: [train.py:187-207]()

## Diffusion Model Training (Optional)

The diffusion model provides a post-processing step that can improve audio quality. It's trained separately after the main model using the `train_diff.py` script.

### Training Command

```bash
python train_diff.py -c configs/diffusion.yaml
```

Sources: [README.md:358-362]()

### Diffusion Model Configuration

Key parameters in `diffusion.yaml`:

| Parameter | Description |
|-----------|-------------|
| `cache_all_data` | Whether to load all data into memory |
| `duration` | Duration of audio slices for training |
| `batch_size` | Batch size for training |
| `timesteps` | Total number of diffusion steps (default 1000) |
| `k_step_max` | Maximum diffusion steps to train (0 = train all steps) |

Sources: [README.md:294-303]()

## Training Progress Monitoring

The training process provides several ways to monitor progress:

1. **Console Logs**: Display loss values, learning rate, and other metrics
2. **TensorBoard Visualizations**:
   - Loss curves for generator and discriminator
   - Spectrograms of real and generated audio
   - Audio samples from evaluation
   - F0 predictions (if enabled)

The training script automatically logs these metrics at intervals specified by `log_interval` and `eval_interval` parameters.

Sources: [train.py:215-254](), [train.py:276-325]()

## Checkpoint Management

During training, model checkpoints are saved at regular intervals:

1. Generator checkpoint: `G_{step}.pth`
2. Discriminator checkpoint: `D_{step}.pth`

The training can be resumed from the latest checkpoint. You can control how many checkpoints to keep with the `keep_ckpts` parameter in `config.json`.

Sources: [train.py:257-264]()

## Distributed Training

The training script supports distributed training across multiple GPUs using PyTorch's Distributed Data Parallel (DDP). This is handled automatically when multiple GPUs are detected.

```mermaid
flowchart TD
    subgraph "Multi-GPU Training"
        Main["Main Process"] --> |"spawn processes"| GPU1["GPU 0 Process"]
        Main --> |"spawn processes"| GPU2["GPU 1 Process"]
        Main --> |"spawn processes"| GPU3["GPU N Process"]
        
        GPU1 --> |"backward"| GradSync["Gradient Synchronization"]
        GPU2 --> |"backward"| GradSync
        GPU3 --> |"backward"| GradSync
        
        GradSync --> GPU1Update["Update Model on GPU 0"]
        GradSync --> GPU2Update["Update Model on GPU 1"]
        GradSync --> GPU3Update["Update Model on GPU N"]
    end
```

Sources: [train.py:35-44](), [train.py:56-57]()

## Tips for Successful Training

1. **GPU Memory Management**:
   - Adjust `batch_size` based on your GPU memory
   - Enable `fp16_run` for mixed precision training to reduce memory usage

2. **Training Stability**:
   - Start with pre-trained models (`G_0.pth`, `D_0.pth`) for better stability
   - Monitor the loss values - they should generally decrease over time
   - If training becomes unstable, try reducing the learning rate

3. **Training Duration**:
   - The number of steps needed depends on the dataset size and complexity
   - For good results, usually 30,000+ steps are needed
   - Models continue to improve with more training steps

4. **Data Quality Impact**:
   - Clean, consistent audio data produces better models
   - Sufficient data per speaker (15+ minutes) is recommended for good results

Sources: [README.md:345-362]()

## Troubleshooting Common Training Issues

| Issue | Possible Solutions |
|-------|-------------------|
| Out of memory error | Reduce batch size, enable fp16_run, use shorter audio segments |
| NaN loss values | Reduce learning rate, check for corrupted audio files, restart from earlier checkpoint |
| Poor audio quality | Train longer, use more data, ensure data quality, try different F0 predictors |
| Slow training | Enable all_in_mem if you have enough RAM, use more GPUs, reduce eval_interval |
| Unstable GAN training | Use pre-trained models, balance generator and discriminator loss weights |

Sources: [README.md]() (implied from general guidance)

## After Training

Once training is complete, you can:

1. Use the trained model for inference (see [Inference](#5))
2. Compress the model to reduce its size (see [Model Compression](#6))
3. Export the model to ONNX format for deployment (see [Deployment](#8))

The trained models will be saved in the `logs/44k` directory, with the main model files being the latest `G_*.pth` and the diffusion model (if trained) in `logs/44k/diffusion/model_*.pt`.

Sources: [README.md:363-364]()

---

# Page: Main Model Training

# Main Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_utils.py](data_utils.py)
- [modules/commons.py](modules/commons.py)
- [modules/losses.py](modules/losses.py)
- [train.py](train.py)

</details>



This document explains the process of training the main singing voice conversion (SVC) model in so-vits-svc. It covers the training workflow, architecture, and key components involved in the training process. For training additional modules like the diffusion model, cluster model, or feature retrieval index, please refer to the respective documentation ([Diffusion Model Training](#4.2), [Cluster Model Training](#4.3), and [Feature Retrieval Index](#4.4)).

## Overview of the Training Process

The main SVC model in so-vits-svc is trained using a GAN-based approach with a generator (`SynthesizerTrn`) and a discriminator (`MultiPeriodDiscriminator`). The training process involves optimizing both networks through adversarial training, with additional specialized losses to improve voice conversion quality.

```mermaid
flowchart TD
    subgraph "Training Data Pipeline"
        data["Preprocessed Data"] --> 
        DataLoader["TextAudioSpeakerLoader"]
        DataLoader --> Collate["TextAudioCollate"]
        Collate --> Batch["Training Batch"]
    end

    subgraph "Model Components"
        G["SynthesizerTrn (Generator)"]
        D["MultiPeriodDiscriminator"]
    end

    subgraph "Training Process"
        Batch --> Features["c, f0, spec, y, spk, lengths, uv, volume"]
        Features --> G
        G --> y_hat["Generated Audio (y_hat)"]
        Features --> D_real["Discriminator Real Input"]
        y_hat --> D_fake["Discriminator Fake Input"]
        D_real --> D
        D_fake --> D
        D --> D_loss["Discriminator Loss"]
        D_loss --> Optimization["Optimization"]
        
        y_hat --> MelConversion["Mel Spectrogram Conversion"]
        MelConversion --> mel_loss["Mel Spectrogram Loss"]
        G --> kl_loss["KL Divergence Loss"]
        D --> feature_loss["Feature Matching Loss"]
        D --> generator_loss["Generator Adversarial Loss"]
        
        mel_loss --> G_loss["Total Generator Loss"]
        kl_loss --> G_loss
        feature_loss --> G_loss
        generator_loss --> G_loss
        G_loss --> Optimization
    end

    Optimization --> ModelCheckpoints["Model Checkpoints"]
```

Sources: [train.py:34-134](), [train.py:135-173]()

## Training Setup and Initialization

The training setup involves loading hyperparameters, initializing models, optimizers, and data loaders. The system supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel (DDP).

```mermaid
flowchart LR
    subgraph "Training Initialization"
        Config["Hyperparameters (hps)"] --> ModelInit["Model Initialization"]
        Config --> OptimizerInit["Optimizer Setup"]
        Config --> DataLoaderInit["DataLoader Setup"]
        
        ModelInit --> G["SynthesizerTrn"]
        ModelInit --> D["MultiPeriodDiscriminator"]
        
        OptimizerInit --> OptimG["AdamW for Generator"]
        OptimizerInit --> OptimD["AdamW for Discriminator"]
        
        G --> DDP_G["DDP Wrapper"]
        D --> DDP_D["DDP Wrapper"]
        
        DataLoaderInit --> TrainLoader["Training DataLoader"]
        DataLoaderInit --> EvalLoader["Evaluation DataLoader"]
        
        Config --> ScalerInit["GradScaler for FP16"]
        Config --> TensorboardInit["SummaryWriter Setup"]
    end
```

Sources: [train.py:34-67](), [train.py:74-114]()

### Key Initialization Steps:

1. **Hyperparameter Loading**: The system loads hyperparameters from a configuration file using `utils.get_hparams()`.
2. **Multi-GPU Setup**: If multiple GPUs are available, the system initializes distributed training using PyTorch's DDP.
3. **Model Initialization**:
   - The generator (`SynthesizerTrn`) is initialized with parameters from the hyperparameters.
   - The discriminator (`MultiPeriodDiscriminator`) is initialized with spectral normalization if specified.
4. **Optimizer Setup**:
   - AdamW optimizers are created for both the generator and discriminator with learning rates and parameters from the hyperparameters.
5. **Data Loading**:
   - Training and evaluation datasets are loaded using `TextAudioSpeakerLoader`.
   - Data loaders are created with the appropriate batch size and collation function.
6. **Checkpoint Loading**:
   - If available, the system loads the latest checkpoints for both models and optimizers.
7. **Learning Rate Scheduling**:
   - Exponential learning rate decay is set up with optional warm-up epochs.

Sources: [train.py:47-114]()

## Data Pipeline

The data pipeline is responsible for loading, preprocessing, and batching the training data.

```mermaid
flowchart TD
    subgraph "Data Pipeline Components"
        AudioFiles["Audio Files (.wav)"] --> AudioLoader["load_wav_to_torch()"]
        FeatureFiles["Feature Files (.f0.npy, .soft.pt)"] --> FeatureLoader["Feature Loading"]
        
        AudioLoader --> AudioNorm["Audio Normalization"]
        AudioNorm --> SpectrogramGen["Spectrogram Generation"]
        
        FeatureLoader --> F0["F0 (Pitch)"]
        FeatureLoader --> UV["UV (Voiced/Unvoiced)"]
        FeatureLoader --> C["Content Vector (c)"]
        FeatureLoader --> Optional["Optional Features (volume)"]
        
        SpectrogramGen --> AlignLength["Length Alignment"]
        F0 --> AlignLength
        UV --> AlignLength
        C --> AlignLength
        Optional --> AlignLength
        
        AlignLength --> RandomSlice["Random Segment Slicing"]
        RandomSlice --> Augmentation["Optional Volume Augmentation"]
        Augmentation --> Collation["Batch Collation & Padding"]
        
        Collation --> TrainingBatch["Training Batch"]
    end
```

Sources: [data_utils.py:18-93](), [data_utils.py:94-119](), [data_utils.py:131-185]()

### Key Data Pipeline Components:

1. **TextAudioSpeakerLoader**: 
   - Loads audio files and their corresponding features.
   - Normalizes audio data and computes spectrograms if not pre-computed.
   - Loads fundamental frequency (F0), voiced/unvoiced flags, and content vectors.
   - Optionally loads volume information if volume embedding is enabled.
   - Aligns the lengths of different features.

2. **Random Segment Selection**:
   - For training efficiency, the pipeline randomly selects segments from longer audio files.
   - Implements optional volume augmentation by scaling audio and recomputing spectrograms.

3. **TextAudioCollate**:
   - Collates individual samples into batches.
   - Handles variable-length sequences by sorting and padding.
   - Creates padded tensors for content vectors, F0, spectrograms, waveforms, speaker IDs, and other features.

Sources: [data_utils.py:18-185]()

## Training Loop

The training loop iterates through epochs and batches, updating the generator and discriminator in an adversarial manner.

```mermaid
flowchart TD
    subgraph "Training Loop Process"
        EpochLoop["Epoch Loop"] --> BatchLoop["Batch Loop"]
        
        BatchLoop --> LoadBatch["Load Batch Data"]
        LoadBatch --> GpuTransfer["Transfer to GPU"]
        
        GpuTransfer --> DiscriminatorPhase["Discriminator Update Phase"]
        GpuTransfer --> GeneratorPhase["Generator Update Phase"]
        
        DiscriminatorPhase --> ForwardG1["Generator Forward Pass (Detached)"]
        ForwardG1 --> ForwardD1["Discriminator Forward Pass"]
        ForwardD1 --> DiscLoss["Discriminator Loss Calculation"]
        DiscLoss --> DiscOptim["Discriminator Optimization Step"]
        
        GeneratorPhase --> ForwardG2["Generator Forward Pass"]
        ForwardG2 --> ForwardD2["Discriminator Forward Pass"]
        ForwardD2 --> GenLoss["Generator Losses Calculation"]
        GenLoss --> GenOptim["Generator Optimization Step"]
        
        DiscOptim --> LoggingPhase["Logging & Evaluation"]
        GenOptim --> LoggingPhase
        
        LoggingPhase --> CheckpointSaving["Checkpoint Saving"]
        CheckpointSaving --> LRUpdate["Learning Rate Update"]
        LRUpdate --> NextBatch["Next Batch/Epoch"]
    end
```

Sources: [train.py:116-132](), [train.py:135-273]()

### Training Process Details:

1. **Epoch and Batch Iteration**:
   - The training loop iterates through a specified number of epochs.
   - Each epoch processes all batches from the training data loader.

2. **Learning Rate Warm-up**:
   - If warm-up epochs are specified, the learning rate is linearly increased during these epochs.

3. **Batch Processing**:
   - Each batch contains content vectors, F0, spectrograms, audio waveforms, speaker IDs, lengths, and other features.
   - Data is transferred to the appropriate GPU.

4. **Discriminator Update**:
   - The generator produces audio samples which are passed to the discriminator along with real samples.
   - The discriminator loss is calculated using adversarial losses for real and fake samples.
   - The discriminator's parameters are updated through backpropagation.

5. **Generator Update**:
   - The generator produces audio samples again.
   - Multiple losses are calculated:
     - Mel-spectrogram L1 loss between real and generated spectrograms.
     - KL divergence loss for the flow-based model.
     - Feature matching loss between real and fake discriminator features.
     - Adversarial loss from the discriminator.
     - Optional F0 prediction loss if automatic F0 prediction is enabled.
   - The generator's parameters are updated through backpropagation.

6. **Mixed Precision Training**:
   - Training uses mixed precision (FP16) if enabled, using PyTorch's GradScaler.

7. **Logging and Evaluation**:
   - Training progress, losses, and learning rates are logged periodically.
   - Spectrograms and F0 predictions are visualized in TensorBoard.
   - The model is periodically evaluated on validation data, generating audio samples.

8. **Checkpoint Saving**:
   - Model checkpoints are saved at regular intervals.
   - Optional cleanup of old checkpoints to save disk space.

9. **Learning Rate Scheduling**:
   - Learning rates for both generator and discriminator are updated according to the exponential decay schedule.

Sources: [train.py:135-273]()

## Loss Functions

The training process uses multiple loss functions to optimize the generator and discriminator.

| Loss Function | Description | Used For | Implementation |
|---------------|-------------|----------|---------------|
| Discriminator Loss | Mean squared error loss for real/fake classification | Discriminator | [modules/losses.py:15-28]() |
| Generator Adversarial Loss | Mean squared error loss for fooling the discriminator | Generator | [modules/losses.py:31-40]() |
| Feature Matching Loss | L1 loss between discriminator features for real and generated audio | Generator | [modules/losses.py:4-12]() |
| Mel-Spectrogram Loss | L1 loss between real and generated mel-spectrograms | Generator | [train.py:202]() |
| KL Divergence Loss | KL divergence for the flow-based model's latent space | Generator | [modules/losses.py:43-58]() |
| F0 Prediction Loss | MSE loss for F0 prediction (if enabled) | Generator | [train.py:206]() |

Sources: [modules/losses.py:1-58](), [train.py:187-207]()

## Evaluation Process

The model is periodically evaluated during training to monitor its performance and generate samples.

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        EvalTrigger["Evaluation Interval Trigger"] --> ModelEvalMode["Set Model to Eval Mode"]
        ModelEvalMode --> LoadEvalBatch["Load Evaluation Batch"]
        LoadEvalBatch --> ProcessFeatures["Process Input Features"]
        ProcessFeatures --> ModelInference["Model Inference"]
        ModelInference --> GenerateAudio["Generate Audio Samples"]
        GenerateAudio --> ComputeMel["Compute Mel-Spectrograms"]
        ComputeMel --> Visualization["Visualize Results"]
        Visualization --> TensorBoard["Log to TensorBoard"]
        TensorBoard --> ModelTrainMode["Set Model to Train Mode"]
    end
```

Sources: [train.py:276-325]()

### Evaluation Steps:

1. The model is set to evaluation mode to disable dropout and other training-specific behaviors.
2. Validation data is processed in batches of size 1.
3. The generator model performs inference using the input features.
4. Generated audio and mel-spectrograms are created.
5. Results are visualized and logged to TensorBoard, including:
   - Generated and ground truth audio samples.
   - Generated and ground truth mel-spectrograms.
6. The model is set back to training mode after evaluation.

Sources: [train.py:276-325]()

## Hyperparameters and Configuration

Training is controlled by a set of hyperparameters defined in the configuration file. Key hyperparameters include:

| Category | Parameter | Description |
|----------|-----------|-------------|
| Training | batch_size | Number of samples per training batch |
| Training | epochs | Total number of training epochs |
| Training | learning_rate | Initial learning rate for optimizers |
| Training | lr_decay | Learning rate decay factor |
| Training | warmup_epochs | Number of epochs for learning rate warm-up |
| Training | fp16_run | Whether to use mixed precision training |
| Training | eval_interval | Interval for evaluation and checkpoint saving |
| Training | log_interval | Interval for logging training progress |
| Model | n_mel_channels | Number of mel-spectrogram channels |
| Model | filter_length | FFT size for spectrogram computation |
| Model | hop_length | Hop size for spectrogram computation |
| Model | win_length | Window size for spectrogram computation |
| Loss | c_mel | Weight for mel-spectrogram loss |
| Loss | c_kl | Weight for KL divergence loss |

Sources: [train.py:38](), [train.py:110-114]()

## Running the Training Process

To train the main SVC model, execute the `train.py` script with the appropriate configuration file:

1. Ensure that data preprocessing and feature extraction have been completed.
2. Use the `python train.py` command to start the training process.
3. Monitor the training progress through logging and TensorBoard visualizations.
4. The trained model checkpoints will be saved in the specified model directory.

The training process automatically handles distributed training if multiple GPUs are available, and will resume from the latest checkpoint if the training was interrupted.

Sources: [train.py:34-45](), [train.py:92-105]()

## Practical Tips for Training

1. **Memory Management**:
   - If you have sufficient RAM, set `all_in_mem=True` in the configuration to load all data into memory for faster training.
   - Adjust batch size based on your GPU memory capacity.

2. **Training Duration**:
   - Training typically requires several thousand steps for good results.
   - Use TensorBoard to monitor the convergence of different loss components.

3. **Checkpoint Management**:
   - Set `keep_ckpts` in the configuration to control how many checkpoints to retain.
   - Checkpoints can be large, so manage disk space accordingly.

4. **Hyperparameter Tuning**:
   - The weights for different loss components can be adjusted to emphasize different aspects of voice conversion quality.
   - Learning rate and scheduler parameters significantly affect training stability and convergence.

5. **Multi-GPU Training**:
   - The system uses PyTorch's DistributedDataParallel for efficient multi-GPU training.
   - Adjust the port parameter if you encounter port conflicts.

Sources: [train.py:41-45](), [train.py:61-65](), [train.py:262-264]()

---

# Page: Diffusion Model Training

# Diffusion Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs_template/diffusion_template.yaml](configs_template/diffusion_template.yaml)
- [diffusion/data_loaders.py](diffusion/data_loaders.py)
- [diffusion/diffusion.py](diffusion/diffusion.py)
- [diffusion/onnx_export.py](diffusion/onnx_export.py)
- [diffusion/solver.py](diffusion/solver.py)
- [diffusion/unit2mel.py](diffusion/unit2mel.py)
- [preprocess_hubert_f0.py](preprocess_hubert_f0.py)
- [train_diff.py](train_diff.py)

</details>



## Purpose and Overview

This document explains how to train a diffusion model for enhancing the quality of vocal conversions in the so-vits-svc system. The diffusion model is an optional component that can improve the quality of generated mel-spectrograms through a process of iterative denoising. It serves as a post-processing step to refine the output of the main voice conversion model.

For information about training the main SVC model, see [Main Model Training](#4.1). For using the trained diffusion model during inference, see [Shallow Diffusion](#6.1).

## Diffusion Model Architecture

```mermaid
flowchart TB
    subgraph "Diffusion Model Components"
        direction TB
        Input["Input Features\n(Content, F0, Volume)"] --> Embeddings
        
        subgraph Embeddings["Embedding Layers"]
            UnitEmbed["unit_embed\n(Content)"]
            F0Embed["f0_embed\n(Pitch)"]
            VolEmbed["volume_embed\n(Volume)"]
            SpkEmbed["spk_embed\n(Speaker)"]
        end
        
        Embeddings --> Combined["Combined Embedding"]
        Combined --> DiffProcess
        
        subgraph DiffProcess["Diffusion Process"]
            GaussianDiff["GaussianDiffusion"]
            WaveNet["WaveNet Denoiser"]
            GaussianDiff --> WaveNet
        end
        
        DiffProcess --> Output["Output Mel-Spectrogram"]
    end
```

Sources: [diffusion/unit2mel.py:61-167](), [diffusion/diffusion.py:63-396]()

The diffusion model architecture consists of:

1. **Unit2Mel Model**: A neural network that converts content features (from speech encoders like HuBERT), F0 (pitch), volume, and speaker information into mel-spectrograms
2. **Embedding Layers**: Separate linear layers for encoding different input features
3. **GaussianDiffusion**: Implements the forward and reverse diffusion processes using a WaveNet-based denoiser

## Prerequisites

Before training the diffusion model, you need to:

1. Complete the data preprocessing with the diffusion flag enabled
2. Prepare the necessary configuration file
3. Have a trained main SVC model (recommended but not strictly required)

## Data Preparation

To prepare data for diffusion model training, run the preprocessing script with the `--use_diff` flag:

```bash
python preprocess_hubert_f0.py --in_dir dataset/44k --use_diff --f0_predictor rmvpe --num_processes 8
```

This step generates additional files required for diffusion training:
- `.mel.npy`: Mel-spectrograms extracted from the audio
- `.aug_mel.npy`: Data-augmented versions of mel-spectrograms
- `.vol.npy`: Volume information
- `.aug_vol.npy`: Augmented volume information

Sources: [preprocess_hubert_f0.py:31-103]()

## Configuration Setup

Create a diffusion configuration file based on the template at `configs_template/diffusion_template.yaml`. Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `timesteps` | Total number of diffusion steps (default: 1000) |
| `k_step_max` | Maximum steps to train (if < timesteps, enables shallow diffusion) |
| `n_layers` | Number of layers in the WaveNet model (default: 20) |
| `n_chans` | Number of channels in WaveNet (default: 512) |
| `n_hidden` | Size of hidden dimensions (default: 256) |
| `use_pitch_aug` | Whether to use pitch augmentation (default: true) |
| `batch_size` | Training batch size (default: 48) |
| `lr` | Learning rate (default: 0.0001) |

Sources: [configs_template/diffusion_template.yaml:1-51]()

## Training Process

```mermaid
sequenceDiagram
    participant DataLoader as "AudioDataset"
    participant Model as "Unit2Mel"
    participant Diffusion as "GaussianDiffusion"
    participant Denoiser as "WaveNet"
    participant Optimizer as "AdamW Optimizer"
    
    Note over DataLoader: Load content features, F0, mel-spectrograms
    DataLoader->>Model: Provide batch (units, f0, volume, mel)
    Model->>Model: Combine embeddings
    Model->>Diffusion: Forward pass
    Diffusion->>Diffusion: Add noise to mel-spectrogram
    Diffusion->>Denoiser: Predict noise
    Denoiser->>Diffusion: Return predicted noise
    Diffusion->>Model: Calculate loss
    Model->>Optimizer: Backpropagate
    Optimizer->>Model: Update weights
    
    Note over Model: Periodically validate and save checkpoints
```

Sources: [train_diff.py:1-77](), [diffusion/solver.py:93-200]()

To start training:

1. **Command:**
   ```bash
   python train_diff.py -c configs/diffusion.yaml
   ```

2. **Training Loop:**
   - Data is loaded in batches from the dataset
   - The model predicts the noise added to the mel-spectrogram
   - Loss is calculated using MSE between predicted and actual noise
   - Model parameters are updated via backpropagation
   - Checkpoints are saved periodically
   - Validation is performed at regular intervals

3. **Training Monitoring:**
   - Loss values are logged during training
   - Mel-spectrograms and audio samples are saved for validation steps
   - Real-time factor (RTF) is calculated to evaluate inference speed

Sources: [diffusion/solver.py:13-90](), [diffusion/diffusion.py:210-223]()

## Data Loading and Augmentation

The diffusion model training uses a specialized data loader that supports various augmentations:

1. **Pitch Augmentation**: Shifts the pitch up or down randomly
2. **Volume Augmentation**: Modifies the volume of the audio
3. **Dynamic Slicing**: Extracts random segments from longer audio files

The `AudioDataset` class handles loading and preprocessing of the training data:

```python
# Key methods of AudioDataset
def __getitem__(self, file_idx):  # Retrieves a training sample
def get_data(self, name_ext, data_buffer):  # Processes the retrieved sample
```

Sources: [diffusion/data_loaders.py:98-285]()

## Inference Methods

The diffusion model supports several inference methods for faster sampling:

| Method | Description | Speed | Quality |
|--------|-------------|-------|---------|
| Standard | Full ancestral sampling | Slowest | Highest |
| DDIM | Denoising Diffusion Implicit Models | Fast | Good |
| DPM-Solver | Differential equation solver-based | Very Fast | Good |
| DPM-Solver++ | Improved DPM-Solver | Very Fast | Good |
| PNDM | Pseudo Numerical Methods | Fast | Good |
| UniPC | Unified Predictor-Corrector | Fast | Good |

The inference speedup factor can be configured in the `infer` section of the config file:

```yaml
infer:
  speedup: 10
  method: 'dpm-solver++'
```

Sources: [diffusion/diffusion.py:256-388]()

## Shallow Diffusion

When `k_step_max` is set to a value less than `timesteps`, the model is trained for shallow diffusion. This technique starts the denoising process from a partially noised state rather than from pure noise, which can produce better results when combined with the output of another model.

During inference, shallow diffusion can be used by providing both:
1. A pre-generated mel-spectrogram from the main SVC model
2. A value for `k_step` that determines how many denoising steps to perform

```python
# Example of shallow diffusion in the forward method
x = self.decoder(x, gt_spec=gt_spec, infer=True, method='dpm-solver', k_step=300)
```

Sources: [diffusion/unit2mel.py:131-166](), [diffusion/diffusion.py:225-255]()

## ONNX Export

The trained diffusion model can be exported to ONNX format for deployment:

```bash
# Export the diffusion model to ONNX
python -m diffusion.onnx_export
```

This creates two ONNX files:
1. `*_encoder.onnx`: The conditioning encoder part
2. `*_diffusion.onnx`: The diffusion model part

Sources: [diffusion/onnx_export.py:135-221]()

## Troubleshooting

Common issues during diffusion model training:

1. **Out of Memory Errors**: Reduce batch size or use gradient accumulation
2. **NaN Loss**: Check learning rate or try gradient clipping
3. **Poor Quality Results**: Try increasing the network size or number of timesteps
4. **Slow Training**: Enable mixed precision training with `amp_dtype: fp16` or `bf16`

If the model can only be used for shallow diffusion and not standalone inference, ensure `k_step_max` equals `timesteps` during training.

Sources: [diffusion/unit2mel.py:141-145]()

## Integration with Main SVC Pipeline

After training, the diffusion model integrates with the main SVC pipeline as an enhancement step. This is configured during inference time rather than requiring changes to the main model.

For detailed information on using the trained diffusion model during inference, see [Shallow Diffusion](#6.1).

---

# Page: Cluster Model Training

# Cluster Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [requirements.txt](requirements.txt)
- [requirements_onnx_encoder.txt](requirements_onnx_encoder.txt)
- [requirements_win.txt](requirements_win.txt)
- [resample.py](resample.py)
- [train_index.py](train_index.py)

</details>



This page documents the process of training and using a cluster model in the so-vits-svc system. The cluster model is an optional component that helps reduce timbre leakage during voice conversion by using K-means clustering. For information about feature retrieval, which serves a similar purpose but uses a different approach, see [Feature Retrieval Index](#4.4).

## Purpose of Cluster Model

The cluster model aims to enhance the similarity of the converted voice to the target speaker's timbre while minimizing unwanted characteristics from the source audio. This addresses a common issue in voice conversion known as "timbre leakage," where elements of the source voice's timbre unintentionally appear in the output.

Sources: [README.md:414-427]()

## How Cluster Models Work

The clustering approach works by grouping similar speech features together and creating representative centroids for each cluster. During inference, input features are matched to these clusters to produce more consistent timbral characteristics.

```mermaid
flowchart TD
    subgraph "Cluster Model Training Process"
        direction LR
        HubertFeats["Extracted Hubert Features"] --> |"K-means Clustering"| Clusters
        Clusters --> |"Create Centroids"| ClusterModel["Cluster Model (kmeans_10000.pt)"]
    end
    
    subgraph "Inference with Cluster Model"
        direction LR
        InputFeats["Input Audio Features"] --> FeatureMatching["Feature-to-Cluster Matching"]
        ClusterModel --> FeatureMatching
        FeatureMatching --> |"Fusion based on ratio"| Combined["Combined Output"]
        NonClusterPath["Regular Conversion Path"] --> |"1 - ratio"| Combined
    end
```

Sources: [README.md:414-427]()

## Trade-offs with Cluster Model

There is an inherent trade-off when using the cluster model:

| Advantage | Disadvantage |
|-----------|--------------|
| Reduces timbre leakage | Can reduce model's clarity |
| Enhances similarity to target speaker | May make pronunciation less distinct |
| Adds consistency to voice characteristics | Slightly increases processing complexity |

The so-vits-svc system addresses this trade-off through a fusion method, allowing you to balance between "sounding like the target speaker" and "having clear enunciation."

Sources: [README.md:414-427]()

## Training Process

Training a cluster model is an optional step that follows the main SVC model training. It has relatively low computational requirements compared to the main model training.

```mermaid
flowchart LR
    subgraph "Data Preparation Flow"
        PreprocessedData["Preprocessed Data"] --> HubertF0["Hubert & F0 Extraction"]
        HubertF0 --> |"Used for"| MainTraining["Main SVC Model Training"]
        HubertF0 --> |"Optional"| ClusterTraining["Cluster Model Training"]
    end
    
    subgraph "Cluster Training Process"
        ClusterTraining --> |"python cluster/train_cluster.py"| KmeansModel["kmeans_10000.pt"]
    end
```

### Training Steps

1. Complete the main SVC model training first (see [Main Model Training](#4.1))
2. Run the cluster model training:

```
python cluster/train_cluster.py
```

3. For GPU acceleration (optional):

```
python cluster/train_cluster.py --gpu
```

4. The trained model will be saved to `logs/44k/kmeans_10000.pt`

### Hardware Requirements

The clustering process is primarily CPU-bound and doesn't require significant resources. Based on reported experiences, training a cluster model for each speaker takes approximately 4 minutes on a 6-core CPU server.

Sources: [README.md:414-427]()

## Using Cluster Models During Inference

The trained cluster model can be used during inference to control timbre leakage. This is done by specifying two parameters in `inference_main.py`:

1. `cluster_model_path`: Path to the trained cluster model
   - Default: `logs/44k/kmeans_10000.pt`

2. `cluster_infer_ratio`: Controls the balance between clustering and non-clustering approaches
   - Range: 0.0 to 1.0
   - 0.0: No clustering effect (clearer pronunciation)
   - 1.0: Full clustering effect (more target-like timbre)
   - Recommended: 0.5 (balanced approach)

```mermaid
flowchart TD
    subgraph "Inference Pipeline with Cluster Model"
        InputAudio["Input Audio"] -->|"Extract Features"| InputFeatures["Content & F0 Features"]
        InputFeatures -->|"Main SVC Model"| RawOutput["Initial Converted Audio"]
        
        ClusterModel["Cluster Model\n(kmeans_10000.pt)"] -->|"Apply with ratio"| ClusteredFeatures["Clustered Features"]
        InputFeatures -->|"Apply clustering"| ClusteredFeatures
        
        ClusteredFeatures -->|"cluster_infer_ratio"| MixedOutput["Mixed Output"]
        RawOutput -->|"1 - cluster_infer_ratio"| MixedOutput
        
        MixedOutput --> FinalAudio["Final Converted Audio"]
    end
```

### Command Line Example

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "target_speaker" -cm "logs/44k/kmeans_10000.pt" -cr 0.5
```

Where:
- `-cm` specifies the cluster model path
- `-cr` specifies the cluster inference ratio

Sources: [README.md:383-388]()

## Comparison with Feature Retrieval

The so-vits-svc system offers two approaches for timbre control:

| Aspect | Cluster Model | Feature Retrieval |
|--------|---------------|-------------------|
| Training Command | `python cluster/train_cluster.py` | `python train_index.py -c configs/config.json` |
| Output File | `logs/44k/kmeans_10000.pt` | `logs/44k/feature_and_index.pkl` |
| Inference Performance | Faster | Slower |
| Pronunciation Quality | May reduce clarity | Better pronunciation preservation |
| Activation Flag | Default when using `-cm` and `-cr` | Requires `--feature_retrieval` flag |

Both methods serve the same purpose of reducing timbre leakage, but they use different approaches and have different trade-offs. Feature retrieval generally provides better enunciation but at the cost of slower inference speed.

Sources: [README.md:429-445](), [train_index.py:1-30]()

## Implementation Details

The cluster model uses the K-means algorithm for clustering the Hubert features extracted from the training data. The model is trained on a per-speaker basis, creating clusters that represent the specific timbral characteristics of each target speaker.

During inference, the system performs a weighted combination between:
1. The direct output from the main SVC model
2. The output after applying cluster-based feature matching

The weighting is controlled by the `cluster_infer_ratio` parameter, allowing fine-tuning of the balance between timbre accuracy and pronunciation clarity.

Sources: [README.md:414-427]()

## Best Practices

- **Start with a ratio of 0.5**: This provides a balanced approach between timbre similarity and pronunciation clarity.
- **Adjust based on results**: If the output sounds unclear, decrease the ratio. If timbre leakage is noticeable, increase it.
- **Consider training dataset**: For speakers with limited training data, the cluster model can help maintain more consistent timbre.
- **Experiment with both methods**: Try both clustering and feature retrieval to see which works better for your specific use case.

Sources: [README.md:414-427](), [README.md:429-445]()

## Integration with Overall Workflow

The cluster model training fits into the overall so-vits-svc workflow as an optional enhancement step after the main model training:

```mermaid
flowchart TB
    subgraph "Overall SVC Workflow"
        direction TB
        DataPrep["Data Preparation"] --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> MainTraining["Main SVC Model Training"]
        
        MainTraining --> OptionalSteps["Optional Enhancement Training"]
        
        OptionalSteps --> |"Option 1"| ClusterTraining["Cluster Model Training"]
        OptionalSteps --> |"Option 2"| FeatureIndex["Feature Retrieval Index"]
        OptionalSteps --> |"Option 3"| DiffusionModel["Diffusion Model Training"]
        
        ClusterTraining & FeatureIndex & DiffusionModel --> Inference["Inference"]
        Inference --> ConvertedAudio["Converted Audio"]
    end
```

Sources: [README.md:347-366](), [README.md:414-427](), [README.md:429-445]()

---

# Page: Feature Retrieval Index

# Feature Retrieval Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [requirements.txt](requirements.txt)
- [requirements_onnx_encoder.txt](requirements_onnx_encoder.txt)
- [requirements_win.txt](requirements_win.txt)
- [resample.py](resample.py)
- [train_index.py](train_index.py)

</details>



Feature Retrieval Index is an optional enhancement component in the so-vits-svc system that helps reduce timbre leakage while maintaining clear pronunciation during voice conversion. It works by retrieving and using similar features from the training dataset during inference.

For information about the overall inference process, see [Inference](#5), and for details about other timbre leakage control methods, see [Timbre Leakage Control](#6.2).

## Overview and Purpose

The Feature Retrieval Index provides an alternative to the cluster-based approach for timbre leakage control. While both methods aim to reduce the source voice characteristics leaking into the converted output, Feature Retrieval generally offers better enunciation clarity at the cost of slightly slower inference speed.

Key benefits of Feature Retrieval include:
- Reduced timbre leakage compared to standard conversion
- Better pronunciation than the clustering approach
- Linear control over the balance between retrieved features and standard processing

Title: Feature Retrieval in System Architecture

```mermaid
graph TD
    Input["Input Audio"] --> FeatureExtraction["Speech Encoder\n(HuBERT/ContentVec)"]
    FeatureExtraction --> ContentFeatures["Content Features"]
    Input --> F0Extract["F0 Extraction"]
    
    ContentFeatures --> |"Standard Path"| MainModel["SVC Main Model"]
    F0Extract --> MainModel
    
    ContentFeatures --> |"Feature Retrieval Path"| FeatureRetrieval["Feature Retrieval Index\n(feature_and_index.pkl)"]
    FeatureRetrieval --> |"Retrieved Features"| FeatureMixer["Feature Mixer"]
    ContentFeatures --> FeatureMixer
    FeatureMixer --> |"Blended Features"| MainModel
    
    MainModel --> OutputAudio["Converted Audio"]
    
    style FeatureRetrieval stroke:#000,stroke-width:2px
```

Sources: [README.md:429-445](), [README_zh_CN.md:430-445]()

## How Feature Retrieval Works

The Feature Retrieval system creates an index of content features from the training dataset. During inference, when a new input is processed, the system:

1. Extracts content features from the input audio
2. Queries the index to find similar content features from the training dataset
3. Blends the original and retrieved features according to a specified ratio
4. Feeds the blended features to the SVC model for voice conversion

This process helps maintain the target speaker's voice characteristics more accurately while preserving clear pronunciation.

Title: Feature Retrieval Process Flow

```mermaid
sequenceDiagram
    participant Source as "Source Audio"
    participant Encoder as "Speech Encoder"
    participant Index as "Feature Retrieval Index"
    participant Mixer as "Feature Mixer"
    participant Model as "SVC Model"
    participant Output as "Output Audio"
    
    Source->>Encoder: Extract content features
    Encoder->>Index: Query for similar features
    Index->>Mixer: Return top-K similar features
    Encoder->>Mixer: Send original features
    Note over Mixer: Mix with ratio (cluster_infer_ratio)
    Mixer->>Model: Feed blended features
    Model->>Output: Generate converted audio
```

Sources: [README.md:429-445](), [README_zh_CN.md:430-445]()

## Training a Feature Retrieval Index

Training a Feature Retrieval Index is a separate process that should be performed after the standard data preprocessing steps and HuBERT/F0 feature extraction.

Title: Feature Retrieval Index Training Workflow

```mermaid
graph TD
    PreprocessedData["Preprocessed Dataset\n(dataset/44k)"] --> TrainIndex["Train Feature Retrieval Index\n(train_index.py)"]
    TrainIndex --> SaveIndex["Save Index to File\n(feature_and_index.pkl)"]
    
    subgraph "Prerequisites"
        Raw["Raw Audio"] --> Preprocess["Preprocessing\n(resample.py)"]
        Preprocess --> FeatureExtract["Feature Extraction\n(preprocess_hubert_f0.py)"]
        FeatureExtract --> PreprocessedData
    end
```

To train a Feature Retrieval Index, run the following command:

```bash
python train_index.py -c configs/config.json
```

### Command Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `-c`, `--config` | Path to configuration file | `./configs/config.json` |
| `--root_dir` | Path to the dataset directory | `dataset/44k` |
| `--output_dir` | Path to output directory for the index | `logs/44k` |

The trained index will be saved as `feature_and_index.pkl` in the specified output directory.

Sources: [train_index.py:1-30](), [README.md:434-437](), [README_zh_CN.md:434-440]()

## Using Feature Retrieval in Inference

To enable Feature Retrieval during inference, add the `--feature_retrieval` flag to your inference command:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
                         -n "input.wav" -t 0 -s "speaker_name" \
                         --feature_retrieval -cr 0.5
```

### Key Parameters for Feature Retrieval

| Parameter | Description | Default/Recommended Value |
|-----------|-------------|---------------------------|
| `--feature_retrieval` | Enable feature retrieval (disables clustering if enabled) | N/A (flag) |
| `-cm`, `--cluster_model_path` | Path to the feature retrieval index file | `logs/44k/feature_and_index.pkl` |
| `-cr`, `--cluster_infer_ratio` | Proportion of feature retrieval to use (0-1) | Recommended: 0.5 |

The `cluster_infer_ratio` parameter controls the balance between using retrieved features and the original features:
- `0`: Do not use feature retrieval at all
- `1`: Use only retrieved features
- `0.5`: Equal balance between retrieved and original features (recommended starting point)

Sources: [README.md:390-393](), [README_zh_CN.md:392-395]()

## Performance Considerations

Feature Retrieval involves trade-offs between audio quality and system performance:

| Aspect | Impact |
|--------|--------|
| Timbre Leakage | Reduced compared to standard conversion |
| Pronunciation | Better than clustering approach |
| Inference Speed | Slower than standard conversion or clustering |
| Memory Usage | Higher due to index loading |

To find the optimal settings for your specific use case, experiment with different `cluster_infer_ratio` values.

Sources: [README.md:429-445](), [README_zh_CN.md:430-445]()

## Compatibility with Other Features

Feature Retrieval is mutually exclusive with the Cluster-based approach - enabling one will automatically disable the other. However, it can be used in conjunction with other enhancements like Shallow Diffusion and NSF-HIFIGAN.

Title: Feature Retrieval in Voice Conversion Pipeline

```mermaid
flowchart LR
    Input["Input Audio"] --> F0Extract["F0 Extraction"]
    Input --> ContentExtract["Content Extraction"]
    
    subgraph "Timbre Control Methods (Choose One)"
        direction TB
        Clustering["Cluster Model\n(kmeans_10000.pt)"]
        FeatureRetrieval["Feature Retrieval\n(feature_and_index.pkl)"]
        NoEnhancement["No Enhancement"]
    end
    
    ContentExtract --> EnhancementChoice{"Enhancement\nChoice"}
    EnhancementChoice --> Clustering
    EnhancementChoice --> FeatureRetrieval
    EnhancementChoice --> NoEnhancement
    
    Clustering --> Model["SVC Model"]
    FeatureRetrieval --> Model
    NoEnhancement --> Model
    F0Extract --> Model
    
    Model --> PostProcessChoice{"Post-Processing\nOptions"}
    PostProcessChoice --> NSF["NSF-HIFIGAN"]
    PostProcessChoice --> Diffusion["Shallow Diffusion"]
    PostProcessChoice --> NoPost["No Post-Processing"]
    
    NSF --> Output["Output Audio"]
    Diffusion --> Output
    NoPost --> Output
```

Sources: [README.md:386-393](), [README_zh_CN.md:385-393]()

## Troubleshooting

| Issue | Possible Solution |
|-------|-------------------|
| Index file not found | Ensure `feature_and_index.pkl` exists in the specified path |
| Slow inference | Reduce the `cluster_infer_ratio` value (closer to 0) |
| Poor audio quality | Experiment with different `cluster_infer_ratio` values |
| Insufficient memory | Ensure your system has enough RAM to load the index |

If you encounter persistent issues with Feature Retrieval, you can fall back to standard conversion by omitting the `--feature_retrieval` flag, or try the Cluster-based approach instead.

Sources: [README.md:429-445](), [README_zh_CN.md:430-445]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [inference/infer_tool.py](inference/infer_tool.py)
- [inference_main.py](inference_main.py)
- [utils.py](utils.py)

</details>



This page documents the inference system of so-vits-svc, which is responsible for converting source audio to a target voice using trained models. Inference is the process of applying a trained model to transform input audio in ways specified by various parameters. For information about training the models, see [Training](#4).

## Inference Overview

The so-vits-svc inference system allows you to convert voice characteristics while preserving content, melody, and timing. The system processes input audio through a pipeline that extracts various features, applies transformations, and generates converted audio using trained models.

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        direction LR
        A["Input Audio"] --> B["Feature Extraction"]
        B --> |"Content Features"|C["Speech Encoder"]
        B --> |"Pitch Info"|D["F0 Predictor"]
        B --> |"Volume"|E["Volume Extractor"]
        C --> F["Inference Engine"]
        D --> F
        E --> F
        G["Speaker ID"] --> F
        H["Trained Models"] --> F
        F --> I["Generated Audio"]
        I --> |"Optional"|J["Post-Processing"]
        J --> K["Final Output"]
    end
```

Sources: [inference/infer_tool.py:117-340](), [inference_main.py:14-153]()

## Core Components

### Svc Class

The `Svc` class is the central component that handles the entire inference process. It loads trained models, processes audio data, and generates the converted output.

Key responsibilities:
- Loading models (so-vits, diffusion, vocoder)
- Handling speech encoding
- Processing F0 (pitch) information
- Applying speaker characteristics
- Generating the converted audio

```mermaid
classDiagram
    class Svc {
        +net_g_ms: SynthesizerTrn
        +hubert_model: SpeechEncoder
        +diffusion_model: DiffusionModel
        +vocoder: NSFHifiGAN
        +cluster_model: ClusterModel
        +volume_extractor: VolumeExtractor
        +__init__(model_path, config_path, etc.)
        +load_model(spk_mix_enable)
        +get_unit_f0(wav, tran, etc.)
        +infer(speaker, tran, raw_path, etc.)
        +slice_inference(raw_audio_path, etc.)
        +clear_empty()
        +unload_model()
    }
```

Sources: [inference/infer_tool.py:116-497]()

### Audio Processing

The inference process includes several audio processing steps:

1. **Segmentation**: The input audio is sliced into manageable chunks to handle long files and ensure consistent quality.
2. **Preprocessing**: Audio is resampled to the target sample rate (typically 44.1kHz).
3. **Content Extraction**: A speech encoder (Hubert, ContentVec, etc.) extracts content features.
4. **F0 Extraction**: Pitch information is extracted using one of several F0 predictors.
5. **Volume Extraction**: Volume information is captured for volume embedding.

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        A["Input WAV"] --> B["Format Check/Conversion"]
        B --> C["Audio Slicing"]
        C --> D["Pad Audio Segments"]
        D --> E["Feature Extraction"]
        E --> F["Inference Processing"]
        F --> G["Cross-fade Audio Segments"]
        G --> H["Final Combined Audio"]
    end
```

Sources: [inference/infer_tool.py:356-496](), [utils.py:396-425]()

### Feature Extraction

Feature extraction consists of three main components:

1. **Speech Encoding**: Transforms the audio into a content representation using models like ContentVec or HubertSoft.
2. **F0 (Pitch) Prediction**: Extracts or predicts the fundamental frequency using various algorithms.
3. **Volume Embedding**: Captures the volume dynamics for better voice tone preservation.

```mermaid
flowchart LR
    subgraph "Feature Extraction"
        direction TB
        A["Audio"] --> B["Resample to 16kHz"]
        B --> C["Speech Encoder"]
        C --> D["Content Features"]
        
        A --> E["F0 Predictor"]
        E --> F["Pitch Information"]
        
        A --> G["Volume Extractor"]
        G --> H["Volume Envelope"]
        
        D --> I["Feature Processing"]
        F --> I
        H --> I
        I --> J["Processed Features"]
    end
```

Sources: [inference/infer_tool.py:204-254](), [utils.py:88-153](), [utils.py:560-572]()

## Inference Options

### Speech Encoders

so-vits-svc supports multiple speech encoders for content extraction:

| Encoder | Description | File Path |
|---------|-------------|-----------|
| ContentVec (vec768l12) | 12th layer of ContentVec transformer | vec768l12 |
| ContentVec (vec256l9) | 9th layer of ContentVec transformer | vec256l9 |
| HubertSoft | Soft version of Hubert model | hubertsoft |
| Whisper-ppg | OpenAI Whisper as a PPG extractor | whisper-ppg |
| CNHubertLarge | Chinese Hubert model | cnhubertlarge |
| DPHubert | Distilled and Pruned Hubert | dphubert |
| WavLM | Microsoft WavLM Base+ | wavlmbase+ |

Sources: [utils.py:111-153]()

### F0 Predictors

The system offers several F0 (fundamental frequency) predictors:

| Predictor | Description | Characteristics |
|-----------|-------------|-----------------|
| Parselmouth (pm) | Python interface to Praat | Good general purpose |
| CREPE | Convolutional REPresentation for Pitch Estimation | Accurate but slower |
| DIO | Fast F0 estimation based on vocal fold vibration | Fast, good for clean audio |
| Harvest | High-performance F0 estimator | Good for singing voice |
| RMVPE | Robust Model for Vocal Pitch Estimation | Best for mixed/polyphonic music |
| FCPE | Fast Context-based Pitch Estimator | Optimized for real-time conversion |

Sources: [utils.py:88-109]()

### Enhancement Options

#### NSF HiFiGAN Enhancement

NSF HiFiGAN can improve the quality of the generated audio, particularly for models trained on small datasets.

```python
# Enable NSF HiFiGAN enhancement with:
--enhance
```

Sources: [inference_main.py:33](), [inference/infer_tool.py:186-187]()

#### Shallow Diffusion

Shallow diffusion can resolve certain electrical noise issues by applying a diffusion model to refine the output.

```python
# Enable shallow diffusion with:
--shallow_diffusion
# Configure diffusion parameters:
--diffusion_model_path "path/to/model.pt"
--diffusion_config_path "path/to/config.yaml"
--k_step 100  # Number of diffusion steps
```

Sources: [inference_main.py:34](), [inference_main.py:40-43](), [inference/infer_tool.py:147-161]()

### Timbre Control Options

#### Clustering-based Timbre Control

This feature reduces timbre leakage from the source voice, making the output sound more like the target speaker.

```python
# Enable clustering with:
--cluster_model_path "logs/44k/kmeans_10000.pt"
--cluster_infer_ratio 0.5  # 0=no clustering, 1=only clustering
```

Sources: [inference_main.py:29-30](), [inference/infer_tool.py:172-181]()

#### Feature Retrieval

Feature retrieval is an alternative to clustering that offers better pronunciation while still reducing timbre leakage.

```python
# Enable feature retrieval with:
--feature_retrieval
--cluster_model_path "logs/44k/feature_and_index.pkl"
--cluster_infer_ratio 0.5  # 0=no retrieval, 1=only retrieval
```

Sources: [inference_main.py:37](), [inference/infer_tool.py:173-177]()

### Speaker Mixing

The system supports two kinds of speaker mixing:

1. **Static Mixing**: Combines multiple speaker models into one at a fixed ratio
2. **Dynamic Mixing**: Varies the speaker ratios over time during inference

```mermaid
flowchart LR
    subgraph "Speaker Mixing"
        A["Speaker IDs\nand Weights"] --> B["Mix Speaker Embeddings"]
        B --> C["Apply Mixed Embeddings\nto Model"]
        C --> D["Output with\nMixed Characteristics"]
    end
```

Sources: [inference_main.py:35](), [inference/infer_tool.py:403-441]()

## Command Line Interface

The inference system is typically used through the command line interface via `inference_main.py`.

### Required Parameters

| Parameter | Flag | Description |
|-----------|------|-------------|
| Model Path | `-m, --model_path` | Path to the trained model |
| Config Path | `-c, --config_path` | Path to the model configuration file |
| Clean Names | `-n, --clean_names` | List of input WAV files (in "raw" folder) |
| Transpose | `-t, --trans` | Pitch adjustment in semitones |
| Speaker List | `-s, --spk_list` | Target speaker name(s) |
| Clip | `-cl, --clip` | Force audio slicing (0=auto, value in seconds) |

### Optional Parameters

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| Auto F0 | `-a, --auto_predict_f0` | False | Automatically predict pitch |
| Cluster Model | `-cm, --cluster_model_path` | "" | Path to cluster model or feature index |
| Cluster Ratio | `-cr, --cluster_infer_ratio` | 0 | Clustering or feature retrieval ratio (0-1) |
| Linear Gradient | `-lg, --linear_gradient` | 0 | Cross-fade length between slices (seconds) |
| F0 Predictor | `-f0p, --f0_predictor` | "pm" | F0 predictor algorithm |
| NSF HiFiGAN | `-eh, --enhance` | False | Use NSF HiFiGAN enhancer |
| Shallow Diffusion | `-shd, --shallow_diffusion` | False | Use shallow diffusion |
| Speaker Mix | `-usm, --use_spk_mix` | False | Enable speaker mixing |
| Loudness Adjustment | `-lea, --loudness_envelope_adjustment` | 1 | Loudness envelope fusion ratio |
| Feature Retrieval | `-fr, --feature_retrieval` | False | Use feature retrieval instead of clustering |

Sources: [inference_main.py:14-155]()

## Inference Process Flow

The diagram below illustrates the complete inference process flow:

```mermaid
sequenceDiagram
    participant User
    participant Inference as Inference Script
    participant SVC as Svc Class
    participant Models as Trained Models
    participant Audio as Audio Processing
    
    User->>Inference: Run inference_main.py with parameters
    Inference->>SVC: Initialize Svc with model paths
    SVC->>Models: Load models (sovits, diffusion, etc.)
    Inference->>SVC: slice_inference() with parameters
    SVC->>Audio: Cut audio into segments
    loop For each segment
        Audio->>SVC: Return audio segment
        SVC->>SVC: get_unit_f0() to extract features
        SVC->>Models: Forward features through model
        Models->>SVC: Return generated audio
        alt If shallow_diffusion enabled
            SVC->>Models: Apply diffusion model
        else If enhance enabled
            SVC->>Models: Apply NSF HiFiGAN
        end
        SVC->>Audio: Store processed segment
    end
    Audio->>SVC: Combine segments with cross-fade
    SVC->>Inference: Return final audio
    Inference->>User: Save output file
```

Sources: [inference_main.py:94-153](), [inference/infer_tool.py:356-496]()

## Example Usage

Basic voice conversion:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "target_speaker"
```

With pitch shifting:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t -3 -s "target_speaker"
```

With shallow diffusion:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "target_speaker" -shd -dm "logs/44k/diffusion/model_0.pt" -dc "logs/44k/diffusion/config.yaml"
```

With feature retrieval for timbre control:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "target_speaker" -fr -cr 0.5
```

Sources: [inference_main.py:14-155](), [README.md:364-380]()

## Important Considerations

1. When using `whisper-ppg` speech encoder, set `--clip` to 25 and `-lg` to 1 for proper inference.
2. For singing voice conversion, avoid using `--auto_predict_f0` as it can cause serious pitch issues.
3. NSF HiFiGAN enhancement and shallow diffusion cannot be used together; shallow diffusion will disable NSF HiFiGAN.
4. For higher quality results with longer audio files, use the automatic slicing feature which processes the audio in smaller chunks.
5. Experiment with different F0 predictors for different audio sources; RMVPE generally works best for singing voice, while PM works well for speech.

Sources: [README.md:399-402](), [inference_main.py:33-34]()

---

# Page: Command-Line Inference

# Command-Line Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [inference_main.py](inference_main.py)

</details>



This document provides instructions for performing voice conversion using the command-line interface in so-vits-svc. It covers all available parameters and options for converting audio through trained models via the command line.

For information about using the graphical web interface, see [Web UI](#5.2). For information about performing inference in Google Colab, see [Google Colab Inference](#5.3).

## Overview

The command-line inference interface allows you to convert audio files using trained so-vits-svc models. The main script (`inference_main.py`) provides a wide range of options for controlling the conversion process, including pitch shifting, F0 prediction methods, audio slicing, quality enhancement, timbre control, and diffusion-based processing.

**Command-Line Inference Workflow**

```mermaid
flowchart TD
    subgraph Input
        A["Audio file\n(in 'raw' folder)"]
    end
    
    subgraph Preprocessing
        B["Format conversion\n(to 44.1kHz mono)"]
        C["Audio slicing"]
        D["F0 extraction"]
        E["Content encoder\nfeature extraction"]
    end
    
    subgraph Inference
        F["SVC Model\n(SynthesizerTrn)"]
        G["Optional processing\n(Clustering/Feature retrieval)"]
        H["Optional enhancement\n(Shallow diffusion/NSF-HiFiGAN)"]
    end
    
    subgraph Output
        I["Converted audio\n(in 'results' folder)"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [inference_main.py:13-155]()

## Required Parameters

These parameters must be specified for the inference to work properly:

| Parameter | Flag | Description |
|-----------|------|-------------|
| Model path | `-m`, `--model_path` | Path to the trained model file (e.g., `logs/44k/G_30400.pth`) |
| Config path | `-c`, `--config_path` | Path to the configuration file (e.g., `configs/config.json`) |
| Input files | `-n`, `--clean_names` | List of WAV filenames located in the `raw` folder |
| Pitch shift | `-t`, `--trans` | Pitch adjustment in semitones (can be positive or negative) |
| Speaker | `-s`, `--spk_list` | Target speaker name(s) for conversion |
| Clip length | `-cl`, `--clip` | Forced audio clipping in seconds (0 for automatic slicing) |

Sources: [inference_main.py:19-25]()

## Optional Parameters

### F0 (Pitch) Prediction

F0 (fundamental frequency) prediction is a critical component in voice conversion. so-vits-svc offers several algorithms with different accuracy and performance characteristics:

```mermaid
graph TD
    subgraph "F0 Predictors"
        direction TB
        F0["F0 Prediction\n--f0_predictor"]
        CREPE["crepe\n(High accuracy, slow)"]
        PM["pm\n(Parselmouth - default)"]
        DIO["dio\n(Fast, decent quality)"]
        HARVEST["harvest\n(High performance)"]
        RMVPE["rmvpe\n(Robust for polyphonic audio)"]
        FCPE["fcpe\n(Fast, context-based)"]

        F0 --> CREPE
        F0 --> PM
        F0 --> DIO
        F0 --> HARVEST
        F0 --> RMVPE
        F0 --> FCPE
    end
```

| Parameter | Flag | Description |
|-----------|------|-------------|
| F0 predictor | `-f0p`, `--f0_predictor` | Select F0 prediction algorithm (`crepe`, `pm`, `dio`, `harvest`, `rmvpe`, or `fcpe`) |
| Auto F0 | `-a`, `--auto_predict_f0` | Enable automatic F0 prediction (not recommended for singing voice) |
| F0 filter threshold | `-ft`, `--f0_filter_threshold` | F0 filtering threshold (0-1) when using `crepe` |

Sources: [inference_main.py:28-32](), [inference_main.py:55]()

### Audio Processing

| Parameter | Flag | Description |
|-----------|------|-------------|
| Slice threshold | `-sd`, `--slice_db` | dB threshold for automatic slicing (default: -40) |
| Linear gradient | `-lg`, `--linear_gradient` | Cross-fade length between audio slices in seconds |
| Linear gradient retain | `-lgr`, `--linear_gradient_retain` | Proportion of cross-length to retain (0-1) |
| Pad seconds | `-p`, `--pad_seconds` | Padding seconds added to audio (default: 0.5) |
| Output format | `-wf`, `--wav_format` | Output audio format (default: flac) |

Sources: [inference_main.py:48-53]()

### Quality Enhancement

| Parameter | Flag | Description |
|-----------|------|-------------|
| NSF-HIFIGAN | `-eh`, `--enhance` | Enable NSF-HIFIGAN enhancer |
| Enhancer key adjustment | `-eak`, `--enhancer_adaptive_key` | Adapt enhancer to higher pitched voices (semitones) |
| Noise scale | `-ns`, `--noice_scale` | Controls noise level (affects pronunciation and audio quality) |
| Loudness adjustment | `-lea`, `--loudness_envelope_adjustment` | Input/output loudness envelope ratio (closer to 1 favors output) |

Sources: [inference_main.py:33-36](), [inference_main.py:50-54]()

### Timbre Control

```mermaid
flowchart TD
    subgraph "Timbre Control Options"
        direction TB
        A["Input Audio Features"]
        B["SoVITS Base Model"]
        C1["Clustering Model\n--cluster_model_path"]
        C2["Feature Retrieval\n--feature_retrieval"]
        D["Mixing Ratio\n--cluster_infer_ratio"]
        E["Final Output"]
        
        A --> B
        A --> C1
        A --> C2
        B -- "Base output" --> D
        C1 -- "Cluster output" --> D
        C2 -- "Retrieved output" --> D
        D --> E
        
        classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
    end
```

| Parameter | Flag | Description |
|-----------|------|-------------|
| Cluster model | `-cm`, `--cluster_model_path` | Path to cluster model or feature retrieval index |
| Cluster ratio | `-cr`, `--cluster_infer_ratio` | Mixing ratio (0-1) for cluster or feature retrieval |
| Feature retrieval | `-fr`, `--feature_retrieval` | Enable feature retrieval (disables clustering) |
| Speaker mixing | `-usm`, `--use_spk_mix` | Enable dynamic voice fusion with multiple speakers |

Sources: [inference_main.py:29-30](), [inference_main.py:35-37]()

### Diffusion Parameters

The shallow diffusion feature can help solve electrical sound artifacts in the output:

```mermaid
flowchart LR
    subgraph "Shallow Diffusion Process"
        direction LR
        A["Input Audio"] --> B["SoVITS Model"]
        B --> C["Initial Output"]
        
        D["Diffusion Model\n--diffusion_model_path"] 
        E["Config\n--diffusion_config_path"]
        F["Steps\n--k_step"]
        
        C --> G["Shallow Diffusion"]
        D --> G
        E --> G
        F --> G
        G --> H["Enhanced Output"]
    end
```

| Parameter | Flag | Description |
|-----------|------|-------------|
| Shallow diffusion | `-shd`, `--shallow_diffusion` | Enable shallow diffusion (disables NSF-HIFIGAN) |
| Diffusion model | `-dm`, `--diffusion_model_path` | Path to diffusion model |
| Diffusion config | `-dc`, `--diffusion_config_path` | Path to diffusion config file |
| Diffusion steps | `-ks`, `--k_step` | Number of diffusion steps (default: 100) |
| Second encoding | `-se`, `--second_encoding` | Apply secondary encoding before diffusion |
| Only diffusion | `-od`, `--only_diffusion` | Use only diffusion model (skip SoVITS model) |

Sources: [inference_main.py:34](), [inference_main.py:40-44]()

## Command Structure and Code Relationship

The following diagram shows how command-line arguments map to the internal inference process:

```mermaid
flowchart TD
    subgraph "Command-Line Arguments"
        Args["inference_main.py arguments"]
    end
    
    subgraph "Internal Objects and Methods"
        SvcInit["Svc class initialization\n(inference/infer_tool.py)"]
        SliceInf["slice_inference() method"]
        WriteOut["soundfile.write()\nOutput to results folder"]
    end
    
    Args -- "Model paths,\nDevice, etc." --> SvcInit
    Args -- "Audio paths,\nSpeaker, Pitch,\nProcessing options" --> SliceInf
    SliceInf -- "Converted audio" --> WriteOut

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [inference_main.py:94-104](), [inference_main.py:140-141](), [inference_main.py:151]()

## Usage Examples

### Basic Voice Conversion

This example performs a basic voice conversion with no pitch shift:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "source.wav" -t 0 -s "target_speaker"
```

### Voice Conversion with Pitch Shift

This example shifts the pitch up by 3 semitones:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "source.wav" -t 3 -s "target_speaker"
```

### Using Shallow Diffusion

This example enables shallow diffusion to improve audio quality:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "source.wav" -t 0 -s "target_speaker" -shd -dm "logs/44k/diffusion/model_0.pt" -dc "logs/44k/diffusion/config.yaml"
```

### Using Feature Retrieval

This example uses feature retrieval with a 50% mix ratio:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "source.wav" -t 0 -s "target_speaker" -fr -cr 0.5
```

### Multiple Files and Multiple Speakers

This example processes multiple files with different target speakers:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "file1.wav" "file2.wav" -t 0 -s "speaker1" "speaker2"
```

Sources: [inference_main.py:114-152]()

## Output Files

After processing, converted audio files are saved in the `results` directory with filenames that include:
- The original audio name
- The pitch shift or "auto" if auto-prediction was used
- The target speaker name
- The cluster/feature retrieval ratio (if used)
- The inference mode ("sovits", "sovdiff", or "diff")
- The F0 predictor used
- The specified file format

Example: `source_0key_speaker1_0.5_sovdiff_rmvpe.flac`

Sources: [inference_main.py:150-151]()

## Special Considerations

1. When using the `whisper-ppg` speech encoder for inference, set `--clip` to 25 and `--linear_gradient` to 1 to ensure proper inference.

2. For singing voice conversion, do not enable automatic F0 prediction (`--auto_predict_f0`) as it can cause serious pitch issues.

3. The shallow diffusion option (`--shallow_diffusion`) and NSF-HIFIGAN enhancer (`--enhance`) cannot be used simultaneously.

4. When using a larger clip size (`--clip`), be mindful of potential memory limitations, especially on GPUs with limited VRAM.

Sources: [README.md:399-402](), [inference_main.py:33-34]()

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|------------------|
| Discontinuous audio segments | Increase linear gradient (`-lg`) value |
| Electrical sound artifacts | Enable shallow diffusion (`-shd`) or adjust noise scale (`-ns`) |
| Poor pronunciation clarity | If using clustering or feature retrieval, lower the ratio (`-cr`) |
| Memory errors during inference | Reduce clip length (`-cl`) or process audio in smaller chunks |
| Inconsistent volume | Adjust loudness envelope adjustment parameter (`-lea`) |

Sources: [README.md:379-398](), [inference_main.py:36]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edgetts/tts.py](edgetts/tts.py)
- [edgetts/tts_voices.py](edgetts/tts_voices.py)
- [webUI.py](webUI.py)

</details>



This document provides detailed information about the Web UI component of the So-VITS-SVC system. The Web UI offers a graphical interface for performing voice conversion tasks without requiring command-line knowledge. For command-line inference, see [Command-Line Inference](#5.1).

## Overview

The So-VITS-SVC Web UI is built using the Gradio framework, providing an intuitive interface for loading models, performing voice conversion, and accessing utility tools. It allows users to convert audio files or text to singing voices using trained models with various customization options.

```mermaid
graph TD
    subgraph "Web UI Structure"
        UI["Gradio Web Interface"]
        
        subgraph "Main Tabs"
            InferTab["Inference Tab"]
            ToolsTab["Tools/Lab Features Tab"]
            SettingsRow["Settings Row"]
        end
        
        subgraph "Inference Components"
            ModelOpt["Model Options"]
            InferOpt["Inference Options"]
            AudioConv["Audio Conversion"]
            TextConv["Text-to-Speech Conversion"]
        end
        
        subgraph "Tools Components"
            SpkMix["Speaker Mixing"]
            CompTool["Model Compression"]
        end
        
        UI --> InferTab
        UI --> ToolsTab
        UI --> SettingsRow
        
        InferTab --> ModelOpt
        InferTab --> InferOpt
        InferTab --> AudioConv
        InferTab --> TextConv
        
        ToolsTab --> SpkMix
        ToolsTab --> CompTool
    end
```

Sources: [webUI.py:275-427]()

## Core Architecture

The Web UI acts as a frontend to the So-VITS-SVC inference engine, allowing users to interact with trained models through a browser interface.

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Gradio Web Interface"
    participant Model as "Svc Model"
    participant EdgeTTS as "Edge TTS Service"
    participant Filesystem
    
    User->>WebUI: Upload model files
    WebUI->>Model: Load model (modelAnalysis)
    Model-->>WebUI: Return available speakers
    
    alt Audio-to-Audio Conversion
        User->>WebUI: Upload audio file
        WebUI->>Model: Process audio (vc_fn)
        Model->>Model: Slice inference
        Model-->>Filesystem: Save output file
        Filesystem-->>WebUI: Return output path
        WebUI-->>User: Display result audio
    else Text-to-Audio Conversion
        User->>WebUI: Enter text
        WebUI->>EdgeTTS: Convert text to speech
        EdgeTTS-->>Filesystem: Save TTS output
        Filesystem->>Model: Process TTS audio (vc_fn2)
        Model->>Model: Slice inference
        Model-->>Filesystem: Save output file
        Filesystem-->>WebUI: Return output path
        WebUI-->>User: Display result audio
    end
```

Sources: [webUI.py:82-129](), [webUI.py:142-242](), [edgetts/tts.py:1-47]()

## User Interface Components

### Inference Tab

The Inference tab is the main interface for voice conversion, consisting of four major sections:

1. **Model Settings** - For loading and configuring models
2. **Inference Settings** - For adjusting voice conversion parameters
3. **Audio-to-Audio Conversion** - For converting uploaded audio files
4. **Text-to-Audio Conversion** - For converting text to singing voice

#### Model Settings

The model settings section allows users to load So-VITS-SVC models through two methods:
- **Upload**: Upload model files directly through the browser
- **Local**: Select from models in the local `./trained` directory

Users can also load optional components:
- Diffusion model (for shallow diffusion enhancement)
- Cluster model or feature retrieval model (for timbre control)

#### Inference Settings

This section contains various parameters to control the voice conversion process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| auto_f0 | Enables automatic F0 prediction | False |
| f0_predictor | Selects F0 prediction algorithm | "pm" |
| vc_transform | Pitch shift in semitones | 0 |
| cluster_ratio | Ratio for cluster model mixing | 0 |
| slice_db | Threshold for audio slicing | -40 |
| output_format | Output audio format | "wav" |
| noise_scale | Affects audio quality | 0.4 |
| k_step | Steps for shallow diffusion | 100 |
| pad_seconds | Silent padding to avoid artifacts | 0.5 |
| cl_num | Auto-slice duration in seconds | 0 |
| enhancer_adaptive_key | Adapts enhancer to higher pitch | 0 |
| loudness_envelope_adjustment | Controls loudness envelope | 0 |
| second_encoding | Enables second encoding before diffusion | False |

Sources: [webUI.py:283-359]()

### Tools Tab

The Tools tab provides additional utilities:

1. **Speaker Mixing** - For combining multiple speaker models
2. **Model Compression** - For reducing model size

#### Speaker Mixing

This feature allows users to create new voice models by combining existing ones using two methods:
- **Convex Combination** - Weights are normalized to sum to 1
- **Linear Combination** - Raw weights are used directly

#### Model Compression

This utility compresses trained models to reduce their file size without affecting inference quality. Compressed models cannot be further trained.

Sources: [webUI.py:361-404]()

## Key Functions

### Model Management

The Web UI provides functions for loading and unloading models:

| Function | Purpose |
|----------|---------|
| `modelAnalysis` | Loads models and configurations |
| `modelUnload` | Unloads models and frees memory |
| `scan_local_models` | Discovers local model directories |

The `modelAnalysis` function handles:
- Loading the main SVC model
- Loading optional cluster/feature retrieval models
- Loading optional diffusion models
- Setting up device configuration (CPU/GPU)
- Returning available speakers

Sources: [webUI.py:82-140](), [webUI.py:255-269]()

### Voice Conversion Pipeline

The voice conversion process involves several key functions:

```mermaid
flowchart TD
    subgraph "Web UI Functions"
        VC_FN["vc_fn()"]
        VC_FN2["vc_fn2()"]
        VC_INFER["vc_infer()"]
    end
    
    subgraph "Model Functions"
        SLICE_INF["model.slice_inference()"]
        CLEAR["model.clear_empty()"]
    end
    
    subgraph "External Services"
        EDGETSS["EdgeTTS"]
    end
    
    VC_FN --> VC_INFER
    VC_FN2 --> EDGETSS
    EDGETSS --> VC_INFER
    VC_INFER --> SLICE_INF
    SLICE_INF --> CLEAR
```

The main conversion is handled by:
- `vc_fn`: Processes audio files for conversion
- `vc_fn2`: Converts text to speech using Edge TTS before voice conversion
- `vc_infer`: Core function that calls the model's inference method

Sources: [webUI.py:142-242]()

## EdgeTTS Integration

The Web UI integrates with Microsoft's Edge TTS service to enable text-to-speech functionality before voice conversion.

### Text-to-Speech Process

1. User enters text and selects language/voice options
2. EdgeTTS converts text to speech with specified parameters
3. The generated speech is then processed through the So-VITS-SVC model
4. The result is a singing voice conversion of the generated speech

The EdgeTTS component supports numerous voices across different languages, with options to adjust:
- Speaking rate
- Volume
- Gender selection

Sources: [webUI.py:216-242](), [edgetts/tts.py:1-47](), [edgetts/tts_voices.py:1-306]()

## Usage Workflow

The typical workflow for using the Web UI consists of:

1. **Load Model**: Upload or select a model and necessary configuration files
2. **Configure Settings**: Adjust inference parameters based on desired output
3. **Input**: Upload audio file or enter text for conversion
4. **Convert**: Click the conversion button to process the input
5. **Output**: Play or download the converted audio

For advanced features:
- Use speaker mixing to create blended voice models
- Compress models for easier distribution
- Experiment with different F0 predictors and enhancement options

Sources: [webUI.py:275-427]()

## Technical Details

### GPU Support

The Web UI automatically detects available CUDA devices and allows users to select specific GPUs for inference. This is particularly useful for systems with multiple GPUs or when managing resource allocation.

```python
cuda = {}
if torch.cuda.is_available():
    for i in range(torch.cuda.device_count()):
        device_name = torch.cuda.get_device_properties(i).name
        cuda[f"CUDA:{i} {device_name}"] = f"cuda:{i}"
```

Sources: [webUI.py:37-41]()

### File Handling

Converted audio files are saved in the `results` directory with filenames that reflect the conversion parameters:

```
result_{input_filename}_{speaker_id}_{key_info}_{cluster_ratio}_{model_type}.{format}
```

This naming convention helps track different conversion attempts with varying parameters.

Sources: [webUI.py:166-181]()

## Launching the Web UI

The Web UI is launched by running the `webUI.py` script. It automatically opens in the default web browser at `http://127.0.0.1:7860`.

Sources: [webUI.py:426-427]()

---

# Page: Google Colab Inference

# Google Colab Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain/meta.py](pretrain/meta.py)
- [sovits4_for_colab.ipynb](sovits4_for_colab.ipynb)

</details>



This document explains how to perform voice conversion inference using so-vits-svc in Google Colab. This guide focuses specifically on the inference process in Colab environments. For training in Google Colab, see [Google Colab Setup](#2.2). For inference using the command line or web UI, see [Command-Line Inference](#5.1) or [Web UI](#5.2) respectively.

## Overview of Google Colab Inference

Google Colab provides a free cloud environment with GPU acceleration, making it ideal for running so-vits-svc inference without requiring local hardware. The Colab inference process integrates with Google Drive for storing models, input audio, and converted outputs.

```mermaid
graph TD
    subgraph "Colab Environment Setup"
        Setup["Initial Setup"] --> Mount["Mount Google Drive"]
        Mount --> Models["Load Pretrained Models"]
    end
    
    subgraph "Inference Process"
        Upload["Upload Input Audio"] --> Extract["Feature Extraction"]
        Extract --> Convert["Voice Conversion"]
        Convert --> Download["Download Converted Audio"]
    end
    
    Models --> Extract
    
    subgraph "Storage (Google Drive)"
        GDrive["sovits4data/"]
        GDrive --> InputAudio["raw/"]
        GDrive --> OutputAudio["results/"]
        GDrive --> ModelStorage["logs/44k/"]
    end
    
    Upload -.-> InputAudio
    OutputAudio -.-> Download
    ModelStorage -.-> Models
```

Sources: [sovits4_for_colab.ipynb:87-141]()

## Setting Up the Environment

### 1. Initial Setup

Begin by connecting to a Colab runtime with GPU acceleration, cloning the repository, and installing requirements:

```
!git clone https://github.com/svc-develop-team/so-vits-svc -b 4.1-Stable
%cd /content/so-vits-svc
%pip install --upgrade pip setuptools
%pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu118
```

Sources: [sovits4_for_colab.ipynb:69-84]()

### 2. Mounting Google Drive

Mount your Google Drive to store data and models:

```python
from google.colab import drive
drive.mount("/content/drive")

# Directory to store necessary files
sovits_data_dir = "/content/drive/MyDrive/sovits4data/"
```

This creates a folder structure in your Google Drive:
- `sovits4data/raw/` - For input audio files
- `sovits4data/results/` - For converted output files
- `sovits4data/logs/44k/` - For models
- `sovits4data/configs/` - For configuration files
- `sovits4data/filelists/` - For file lists

Sources: [sovits4_for_colab.ipynb:95-140]()

### 3. Obtaining Pretrained Models

For inference, you'll need pretrained models. You can either:
- Use your own trained models uploaded to Google Drive
- Download pretrained models through the notebook

```python
# Download pretrained main model (example)
D_0_URL = "https://huggingface.co/datasets/ms903/sovits4.0-768vec-layer12/resolve/main/sovits_768l12_pre_large_320k/clean_D_320000.pth"
G_0_URL = "https://huggingface.co/datasets/ms903/sovits4.0-768vec-layer12/resolve/main/sovits_768l12_pre_large_320k/clean_G_320000.pth"
```

Additionally, you may need to download vocoder models for enhancement:

```python
# Download NSF-HiFiGAN vocoder
!curl -L https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip -o nsf_hifigan_20221211.zip
!unzip nsf_hifigan_20221211.zip
!rm -rf pretrain/nsf_hifigan
!mv -v nsf_hifigan pretrain
```

Sources: [sovits4_for_colab.ipynb:143-183](), [sovits4_for_colab.ipynb:560-568]()

## Inference Process

### 1. Uploading Audio Files

There are two ways to provide input audio for conversion:

**Option 1**: Upload through the notebook interface:
```python
%run wav_upload.py --type audio
```

**Option 2**: Manually upload files to `sovits4data/raw/` in your Google Drive

**Note**: Filenames should not contain special symbols like `#`, `$`, `(`, `)`.

Sources: [sovits4_for_colab.ipynb:592-601]()

### 2. Running Inference

Configure the inference parameters and run the conversion:

```python
wav_filename = "YourWAVFile.wav"  # Input audio file
model_filename = "G_210000.pth"   # Model file to use
model_path = "/content/so-vits-svc/logs/44k/" + model_filename
speaker = "YourSpeaker"           # Target speaker
trans = "0"                       # Pitch shift (semitones)
f0_predictor = "crepe"            # F0 prediction algorithm
```

Then run the inference:

```python
!python inference_main.py -n {wav_filename} -m {model_path} -s {speaker} -t {trans} -cr {cluster_infer_ratio} -c {config_path} -cm {kmeans_path} -sd {slice_db} -wf {wav_format} {apf} --f0_predictor={f0_predictor} {ehc}
```

Sources: [sovits4_for_colab.ipynb:622-667]()

### 3. Downloading Converted Audio

After inference completes, download the converted audio:

```python
from google.colab import files
files.download(wav_output)
```

The converted audio files are also saved to `sovits4data/results/` in your Google Drive.

Sources: [sovits4_for_colab.ipynb:672-676]()

## Inference Parameters and Options

```mermaid
flowchart LR
    subgraph "Input Parameters"
        Input["Input Audio"] --> |"-n"| InferenceEngine
        Model["Model Path"] --> |"-m"| InferenceEngine
        Speaker["Target Speaker"] --> |"-s"| InferenceEngine
        PitchShift["Pitch Shift"] --> |"-t"| InferenceEngine
        Config["Config Path"] --> |"-c"| InferenceEngine
    end
    
    subgraph "Optional Parameters"
        F0Predictor["F0 Predictor"] --> InferenceEngine
        ClusterRatio["Cluster Ratio"] --> |"-cr"| InferenceEngine
        ClusterModel["Cluster Model"] --> |"-cm"| InferenceEngine
        SliceDB["Slice DB"] --> |"-sd"| InferenceEngine
        AutoPredictF0["Auto Predict F0"] --> |"-a"| InferenceEngine
        Enhance["Enhance"] --> |"-eh"| InferenceEngine
        WavFormat["Output Format"] --> |"-wf"| InferenceEngine
    end
    
    InferenceEngine["inference_main.py"] --> ConvertedAudio["Converted Audio"]
```

Below are the key parameters for inference:

| Parameter | Flag | Description | Default | Options |
|-----------|------|-------------|---------|---------|
| Input audio | `-n` | Source audio file | - | Any .wav file |
| Model path | `-m` | Path to trained model | - | Path to .pth file |
| Speaker | `-s` | Target speaker identity | - | Any speaker in your model |
| Pitch shift | `-t` | Semitone shift | `0` | Integer value |
| Config path | `-c` | Path to config file | - | Path to config.json |
| F0 predictor | `--f0_predictor` | F0 extraction method | `crepe` | `crepe`, `pm`, `dio`, `harvest`, `rmvpe`, `fcpe` |
| Cluster ratio | `-cr` | Cluster inference ratio | `0` | 0 to 1 |
| Cluster model | `-cm` | Path to kmeans model | - | Path to .pt file |
| Slice DB | `-sd` | Volume threshold for slicing | `-40` | dB value |
| Auto predict F0 | `-a` | Auto predict pitch | Off | Flag (no value) |
| Enhance | `-eh` | Apply NSF-HiFiGAN enhancer | Off | Flag (no value) |
| Output format | `-wf` | Output audio format | `wav` | `wav`, `flac`, etc. |

Sources: [sovits4_for_colab.ipynb:615-667]()

## Advanced Features

### 1. Using F0 Predictors

so-vits-svc supports multiple F0 prediction algorithms, which can be specified with `--f0_predictor`:

```python
f0_predictor = "crepe"  # Options: crepe, pm, dio, harvest, rmvpe, fcpe
```

When using `rmvpe` or `fcpe`, the notebook automatically downloads the required model if not present:

```python
if f0_predictor == "rmvpe" and not os.path.exists("./pretrain/rmvpe.pt"):
  !curl -L https://huggingface.co/datasets/ylzz1997/rmvpe_pretrain_model/resolve/main/rmvpe.pt -o pretrain/rmvpe.pt

if f0_predictor == "fcpe" and not os.path.exists("./pretrain/fcpe.pt"):
  !curl -L https://huggingface.co/datasets/ylzz1997/rmvpe_pretrain_model/resolve/main/fcpe.pt -o pretrain/fcpe.pt
```

Sources: [sovits4_for_colab.ipynb:630-651]()

### 2. Cluster-based Timbre Control

To use cluster-based timbre control, specify a cluster model and inference ratio:

```python
kmeans_filename = "kmeans_10000.pt"
kmeans_path = "/content/so-vits-svc/logs/44k/" + kmeans_filename
cluster_infer_ratio = "0.5"  # Value between 0 and 1
```

For more details on this feature, see [Timbre Leakage Control](#6.2).

Sources: [sovits4_for_colab.ipynb:656-658]()

### 3. Audio Enhancement

Enable NSF-HiFiGAN enhancement to improve the quality of converted audio:

```python
enhance = True
```

This sets the `-eh` flag for the inference command.

Sources: [sovits4_for_colab.ipynb:632-636]()

## Troubleshooting

- **Runtime disconnection**: For long training or inference sessions, Colab may disconnect. The notebook provides a JavaScript snippet to help keep the session alive.

- **Special characters in filenames**: Avoid special characters like `#`, `$`, `(`, `)` in your audio filenames.

- **Missing models**: If you encounter errors about missing models, check that all required models are properly downloaded or uploaded to the correct locations in Google Drive.

- **GPU memory issues**: If you encounter GPU out-of-memory errors, try using smaller audio files or setting a lower batch size.

Sources: [sovits4_for_colab.ipynb:517-540]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This page documents the advanced capabilities of the so-vits-svc system that can significantly enhance voice conversion quality and flexibility. These features go beyond the basic conversion functionality and provide tools for addressing common issues in voice conversion, such as electrical artifacts, timbre leakage, and enabling creative voice modeling techniques.

For basic inference usage, see [Inference](#5). For model architecture details, see [Model Components](#7).

## Shallow Diffusion

Shallow diffusion is a post-processing technique that can significantly improve the quality of synthesized audio by reducing electrical artifacts often found in neural voice conversion.

### Overview

Shallow diffusion uses an additional diffusion model to refine the output from the main SVC model. Unlike a complete diffusion process that would start from pure noise, shallow diffusion begins from an initial prediction (from the SoVITS model) and applies only a partial diffusion process to refine it.

```mermaid
flowchart LR
    subgraph "Shallow Diffusion Process"
        direction LR
        input["Input Audio"] --> feat["Feature Extraction"]
        feat --> sovits["SoVITS Model"]
        sovits --> initial["Initial Prediction"]
        initial --> diffusion["Diffusion Refinement"]
        diffusion --> output["Refined Output"]
    end
    
    subgraph "Diffusion Components"
        direction TB
        noise["Noise Schedule"] --> diffModel["Diffusion Model"]
        ksteps["k-step Process"] --> diffModel
    end
    
    diffusion -.-> diffModel
```

Sources: [README.md:72-73]()

### Training the Diffusion Model

To enable shallow diffusion, you need to train a separate diffusion model alongside your main SVC model.

1. Add the `--use_diff` flag during feature preprocessing:
   ```
   python preprocess_hubert_f0.py --f0_predictor dio --use_diff
   ```

2. Train the diffusion model after training your main model:
   ```
   python train_diff.py -c configs/diffusion.yaml
   ```

The trained diffusion model will be saved to `logs/44k/diffusion/`.

### Key Configuration Parameters

In `diffusion.yaml`:

| Parameter | Description | Recommended Setting |
|-----------|-------------|---------------------|
| `cache_all_data` | Load entire dataset to RAM | Enable if memory >> dataset size |
| `duration` | Audio slice duration for training | Must be < shortest audio in training set |
| `batch_size` | Batch size for training | Adjust based on GPU memory |
| `timesteps` | Total diffusion steps | Default: 1000 |
| `k_step_max` | Maximum diffusion steps to train | 0 for full model, <1000 for partial |

Sources: [README.md:292-303]()

### Using Shallow Diffusion During Inference

To enable shallow diffusion during inference, use the following parameters with `inference_main.py`:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -shd --shallow_diffusion \
    -dm "logs/44k/diffusion/model_0.pt" \
    -dc "configs/diffusion.yaml" \
    -ks 100
```

Key parameters:
- `-shd` or `--shallow_diffusion`: Enable shallow diffusion
- `-dm` or `--diffusion_model_path`: Path to diffusion model
- `-dc` or `--diffusion_config_path`: Path to diffusion config
- `-ks` or `--k_step`: Diffusion steps (higher = closer to diffusion model result)
- `-od` or `--only_diffusion`: Optional, use only diffusion model without SoVITS
- `-se` or `--second_encoding`: Optional, apply additional encoding before diffusion

**Note:** When using shallow diffusion, the NSF_HIFIGAN enhancer will be automatically disabled.

Sources: [README.md:386-400]()

## Timbre Leakage Control

Timbre leakage occurs when characteristics of the source voice remain in the converted output. So-vits-svc provides two methods to reduce this: cluster-based control and feature retrieval.

### Cluster-based Timbre Control

This approach uses K-means clustering to group similar acoustic features, helping to maintain the target speaker's timbre characteristics while reducing source voice leakage.

```mermaid
flowchart TD
    subgraph "Cluster Training"
        direction TB
        trainData["Training Data"] --> extractFeatures["Extract Features"]
        extractFeatures --> kmeans["K-means Clustering"]
        kmeans --> clusterModel["Cluster Model"]
    end
    
    subgraph "Inference with Clustering"
        direction TB
        inputAudio["Input Audio"] --> sourceFeatures["Source Features"]
        sourceFeatures --> featureMapping["Feature Mapping"]
        clusterModel -.-> featureMapping
        featureMapping --> mixRatio["Apply Cluster Ratio"]
        mixRatio --> enhancedOutput["Enhanced Output"]
    end
```

#### Training a Cluster Model

```
python cluster/train_cluster.py [--gpu]
```

The trained model will be saved as `logs/44k/kmeans_10000.pt`.

#### Using Clustering During Inference

Add these parameters to `inference_main.py`:
- `-cm` or `--cluster_model_path`: Path to cluster model (default: `logs/44k/kmeans_10000.pt`)
- `-cr` or `--cluster_infer_ratio`: Mixing ratio between clustering and non-clustering (0-1)
  - `0`: No clustering
  - `1`: Full clustering
  - `0.5`: Equal mix (recommended starting point)

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -cm "logs/44k/kmeans_10000.pt" -cr 0.5
```

Sources: [README.md:413-426](), [cluster/train_cluster.py]()

### Feature Retrieval

Feature retrieval is an alternative to clustering that typically produces clearer enunciation while still reducing timbre leakage, though at the cost of slower inference.

```mermaid
flowchart TD
    subgraph "Feature Index Creation"
        direction TB
        trainData["Training Data"] --> createIndex["Create Feature Index"]
        createIndex --> featureIndex["Feature and Index File"]
    end
    
    subgraph "Inference with Feature Retrieval"
        direction TB
        inputAudio["Input Audio"] --> sourceFeatures["Source Features"]
        sourceFeatures --> retrieveFeatures["Retrieve Similar Features"]
        featureIndex -.-> retrieveFeatures
        retrieveFeatures --> mixRatio["Apply Retrieval Ratio"]
        mixRatio --> enhancedOutput["Enhanced Output"]
    end
```

#### Building a Feature Index

Run the following command after generating hubert and f0 features:

```
python train_index.py -c configs/config.json
```

The feature index will be saved as `logs/44k/feature_and_index.pkl`.

#### Using Feature Retrieval During Inference

Add these parameters to `inference_main.py`:
- `-fr` or `--feature_retrieval`: Enable feature retrieval
- `-cm` or `--cluster_model_path`: Path to feature index (default: `logs/44k/feature_and_index.pkl`)
- `-cr` or `--cluster_infer_ratio`: Mixing ratio (0-1)

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -fr --feature_retrieval \
    -cm "logs/44k/feature_and_index.pkl" -cr 0.5
```

**Note:** When feature retrieval is enabled, clustering will be automatically disabled.

Sources: [README.md:428-445](), [train_index.py]()

### Comparing Timbre Leakage Control Methods

| Method | Timbre Accuracy | Enunciation | Inference Speed | Memory Usage |
|--------|----------------|-------------|----------------|--------------|
| No Control | Low | High | Fast | Low |
| Clustering | Medium | Medium | Fast | Low |
| Feature Retrieval | High | Medium-High | Slower | Higher |

## Speaker Mixing

Speaker mixing allows for combining multiple voice models to create new, hybrid voices. So-vits-svc supports both static (fixed) and dynamic (time-varying) voice mixing.

### Static Speaker Mixing

Static mixing combines multiple models into a single model with fixed mixing ratios, creating a consistent hybrid voice that doesn't exist in reality.

```mermaid
flowchart LR
    subgraph "Static Speaker Mixing"
        direction LR
        model1["Model 1 Parameters"] --> weightedSum["Weighted Sum\nof Parameters"]
        model2["Model 2 Parameters"] --> weightedSum
        model3["Model 3 Parameters"] --> weightedSum
        weightedSum --> hybridModel["Hybrid Model"]
        mixMethod["Mixing Method\n(Convex/Linear)"] -.-> weightedSum
        ratios["Mixing Ratios"] -.-> weightedSum
    end
```

#### Limitations and Requirements

- Only supports single-speaker models (or multi-speaker models with identical speaker counts)
- All models must have the same architecture (same `model` field in config.json)
- Clustering models won't work after mixing

#### Using Static Speaker Mixing

The WebUI provides this functionality under the "Lab Features" section, where you can:
1. Upload multiple models
2. Adjust mixing ratios (typically 0-100)
3. Choose between convex combination (normalized to sum to 1) or linear combination
4. Generate and save the mixed model as `output.pth`

Sources: [README.md:454-487](), [webUI.py]()

### Dynamic Speaker Mixing

Dynamic mixing allows the blend between different speakers to change over time during conversion, creating transitions or evolving voice characteristics.

```mermaid
flowchart TD
    subgraph "Dynamic Speaker Mixing Setup"
        direction TB
        timeline["Speaker Mix Timeline"] --> timeSegments["Time Segments with\nTransition Values"]
        timeSegments --> mixingEngine["Mixing Engine"]
    end
    
    subgraph "Inference with Dynamic Mixing"
        direction TB
        inputAudio["Input Audio"] --> features["Extract Features"]
        features --> dynamicMix["Apply Dynamic Mix\nBased on Timeline"]
        mixingEngine -.-> dynamicMix
        dynamicMix --> output["Mixed Output"]
    end
```

#### Timeline Format

The mixing timeline is defined as a mapping of speaker IDs to time segments and values:

```
Speaker ID: [[start_time1, end_time1, start_value1, end_value1], [start_time2, end_time2, start_value2, end_value2], ...]
```

Rules:
- First start time must be 0
- Last end time must be 1 (times are normalized 0-1)
- Each segment's start time must equal the previous segment's end time
- All speakers must be defined (unused speakers: `[[0., 1., 0., 0.]]`)
- Values linearly transition from start to end within each segment
- System ensures values sum to 1 (convex combination)

#### Using Dynamic Speaker Mixing

Enable with the `-usm` or `--use_spk_mix` parameter during inference:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    --use_spk_mix
```

The mixing timeline must be configured in the `spkmix.py` file.

Sources: [README.md:488-491](), [spkmix.py]()

## Loudness Envelope Adjustment

So-vits-svc can control how the loudness patterns of the source audio affect the converted output.

### Overview

This feature allows you to control whether the converted voice follows:
- The source audio's loudness patterns
- The target speaker's typical loudness patterns
- A blend of both

```mermaid
flowchart LR
    subgraph "Loudness Envelope Adjustment"
        direction LR
        sourceAudio["Source Audio"] --> sourceEnvelope["Source Loudness\nEnvelope"]
        targetModel["Target Speaker\nModel"] --> targetEnvelope["Target Loudness\nCharacteristics"]
        sourceEnvelope --> mixer["Envelope Mixer"]
        targetEnvelope --> mixer
        mixer --> output["Adjusted Output"]
        adjustRatio["Adjustment Ratio"] -.-> mixer
    end
```

### Enabling Loudness Embedding

To enable this feature, add the `--vol_aug` flag during preprocessing:

```
python preprocess_flist_config.py --speech_encoder vec768l12 --vol_aug
```

### Controlling Loudness During Inference

Use the `-lea` or `--loudness_envelope_adjustment` parameter during inference:
- `0`: Use source loudness patterns
- `1`: Use target speaker's typical loudness patterns
- Values between 0-1: Blend the two

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -lea 0.5
```

Sources: [README.md:269-279](), [README.md:392]()

## Automatic F0 Prediction

The SoVITS model can predict pitch (F0) automatically instead of transferring it directly from the source audio.

### Overview

During training, SoVITS learns an F0 prediction model that can generate appropriate pitch contours for the target speaker. This can be useful for spoken voice conversion but is not recommended for singing conversion.

```mermaid
flowchart LR
    subgraph "F0 Prediction Options"
        direction LR
        sourceAudio["Source Audio"] --> sourceF0["Source F0"]
        sourceAudio --> contentFeatures["Content Features"]
        contentFeatures --> f0Predictor["F0 Predictor"]
        f0Predictor --> predictedF0["Predicted F0"]
        
        subgraph "Inference Selection"
            direction TB
            sourceF0 --> f0Selector["F0 Selector"]
            predictedF0 --> f0Selector
            autoMode["Auto Predict Flag"] -.-> f0Selector
            f0Selector --> selectedF0["Selected F0"]
        end
    end
```

### Using Automatic F0 Prediction

Enable with the `-a` or `--auto_predict_f0` parameter during inference:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -a --auto_predict_f0
```

**Warning:** Do not use this feature for singing voice conversion as it will cause serious pitch issues. It is best suited for spoken voice conversion.

Sources: [README.md:407-413](), [README.md:385]()

## NSF-HIFIGAN Enhancer

The NSF-HIFIGAN enhancer can improve the audio quality for some models, particularly those trained on limited datasets.

### Overview

NSF-HIFIGAN is a neural source-filter based vocoder that can enhance the harmonics and overall clarity of the synthesized audio.

```mermaid
flowchart LR
    subgraph "NSF-HIFIGAN Enhancement"
        direction LR
        sourceAudio["Converted Audio"] --> melSpectrogram["Extract Mel-Spectrogram"]
        melSpectrogram --> nsfHifiGan["NSF-HIFIGAN\nVocoder"]
        nsfHifiGan --> enhancedAudio["Enhanced Audio"]
    end
```

### Using the NSF-HIFIGAN Enhancer

1. Download the pre-trained NSF-HIFIGAN model files to `pretrain/nsf_hifigan/`
2. Enable with the `-eh` or `--enhance` parameter during inference:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -eh --enhance
```

**Note:** This feature will be automatically disabled if shallow diffusion is enabled.

Sources: [README.md:159-171](), [README.md:386]()

## Model Compression

After completing training, you can compress the model to approximately 1/3 of its original size by removing training-related information.

### Overview

Trained models contain extra parameters needed for continued training. If you're sure you won't need to train the model further, you can compress it to reduce file size.

```mermaid
flowchart LR
    subgraph "Model Compression"
        direction LR
        fullModel["Full Model\n(with training data)"] --> compression["Compression Process"]
        compression --> deploymentModel["Deployment Model\n(~1/3 original size)"]
    end
```

### Compressing a Model

Use the `compress_model.py` script:

```
python compress_model.py -c="configs/config.json" -i="logs/44k/G_30400.pth" -o="logs/44k/release.pth"
```

Parameters:
- `-c` or `--config`: Path to config file
- `-i` or `--input_model`: Path to original model
- `-o` or `--output_model`: Output compressed model path

Sources: [README.md:447-457]()

## ONNX Export

For deployment in production environments or applications requiring faster inference, models can be exported to the ONNX format.

### Overview

ONNX (Open Neural Network Exchange) is a format designed for model interoperability and optimized inference across different frameworks and platforms.

```mermaid
flowchart LR
    subgraph "ONNX Export Process"
        direction LR
        pythModel["PyTorch Model\n(.pth)"] --> export["ONNX Export"]
        config["config.json"] --> export
        export --> onnxModel["ONNX Model\n(.onnx)"]
    end
    
    subgraph "Deployment"
        direction TB
        onnxModel -.-> deployment["Deployment\nEnvironments"]
        deployment --> apps["Applications\n(Lower Latency)"]
    end
```

### Exporting to ONNX

1. Create a `checkpoints` folder with a subfolder for your project (e.g., `checkpoints/my_model`)
2. Rename your model to `model.pth` and config to `config.json` and place them in the project folder
3. Modify the `path` variable in `onnx_export.py` to match your project folder name
4. Run the export script:

```
python onnx_export.py
```

This will generate `model.onnx` in your project folder.

For speaker mixing support, use `onnx_export_speaker_mix.py` instead.

**Note:** For Hubert encoders, use pre-converted ONNX models from MoeSS as they cannot be directly exported due to unsupported operators.

Sources: [README.md:493-502](), [onnx_export.py]()

---

# Page: Shallow Diffusion

# Shallow Diffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [diffusion/diffusion.py](diffusion/diffusion.py)
- [diffusion/onnx_export.py](diffusion/onnx_export.py)
- [diffusion/solver.py](diffusion/solver.py)
- [diffusion/unit2mel.py](diffusion/unit2mel.py)

</details>



Shallow Diffusion is an optional post-processing technique in so-vits-svc that enhances the quality of voice conversion output by applying a partial diffusion process to the generated mel-spectrograms. This feature can effectively reduce electrical sound artifacts that sometimes occur in raw so-vits-svc output, resulting in smoother and more natural-sounding conversions.

## How Shallow Diffusion Works

Shallow Diffusion takes its name from the partial ("shallow") application of a diffusion model after the main voice conversion process. The technique is based on research from the [DiffSinger paper](https://arxiv.org/abs/2105.02446v3), which introduced diffusion models for singing voice synthesis.

```mermaid
flowchart LR
    subgraph "Main SVC Pipeline"
        Input["Input Audio"] --> FeatureExtract["Feature Extraction"]
        FeatureExtract --> SVC["SVC Model"]
        SVC --> Mel["Output Mel-spectrogram"]
    end

    subgraph "Shallow Diffusion (Optional)"
        Mel --> AddNoise["Add Noise (k-steps)"]
        AddNoise --> Denoise["Denoising Diffusion"]
        Denoise --> EnhancedMel["Enhanced Mel-spectrogram"]
    end

    EnhancedMel --> Vocoder["NSF-HiFiGAN Vocoder"]
    Vocoder --> Output["Final Audio Output"]
```

**Diagram: Shallow Diffusion in the so-vits-svc Pipeline**

Sources: [README.md:72-74](), [diffusion/unit2mel.py:225-234]()

The process works by:

1. Taking the mel-spectrogram output from the main so-vits-svc model
2. Adding a controlled amount of noise (based on a specified k-step value)
3. Running a denoising diffusion process to iteratively remove the noise
4. Producing an enhanced mel-spectrogram with reduced artifacts
5. Converting the enhanced mel-spectrogram to audio using the vocoder

This technique essentially uses a diffusion model as a "refiner" of the primary model's output rather than generating audio from scratch.

## Technical Implementation

The Shallow Diffusion implementation consists of several key components that work together to perform the diffusion and denoising process.

```mermaid
classDiagram
    class Unit2Mel {
        +unit_embed
        +f0_embed
        +volume_embed
        +spk_embed
        +decoder: GaussianDiffusion
        +forward()
        +norm_spec()
        +denorm_spec()
    }
    
    class GaussianDiffusion {
        +denoise_fn: WaveNet
        +timesteps: int
        +k_step_max: int
        +forward()
        +p_sample()
        +q_sample()
        +p_losses()
    }
    
    class WaveNet {
        +n_layers
        +n_chans
        +forward()
    }
    
    Unit2Mel --> GaussianDiffusion: contains
    GaussianDiffusion --> WaveNet: uses for denoising
```

**Diagram: Shallow Diffusion Component Architecture**

Sources: [diffusion/unit2mel.py:61-166](), [diffusion/diffusion.py:63-167]()

### Core Components

1. **Unit2Mel**: The main class that interfaces with the rest of the so-vits-svc system. It takes feature vectors (units), F0 (pitch), volume, and speaker embedding as inputs and produces mel-spectrograms.

2. **GaussianDiffusion**: Implements the core diffusion algorithm, including forward and reverse processes. This class handles the progressive denoising steps that transform a noisy mel-spectrogram into a clean one.

3. **WaveNet**: A neural network architecture used as the denoising function within the diffusion process. It predicts noise that can be removed from the noisy input at each step.

### Diffusion Process in Detail

```mermaid
flowchart TD
    subgraph "Forward Process (Training)"
        Clean["Clean Mel-spectrogram"] --> AddNoise["Add Noise (q_sample)"]
        AddNoise --> Noisy["Noisy Mel-spectrogram"]
        Noisy --> Train["Train Model to Predict Noise"]
    end

    subgraph "Reverse Process (Inference)"
        NoiseStart["Starting Point (k_step)"] --> |"t=k"|Iterate["Iterative Denoising"]
        Iterate --> |"t=k-1"|Iterate
        Iterate --> |"..."|Iterate
        Iterate --> |"t=0"|Final["Clean Mel-spectrogram"]
    end

    Start["Input from SVC Model"] --> Choose["Choose Starting Point (k_step)"]
    Choose --> NoiseStart
```

**Diagram: Forward and Reverse Diffusion Processes**

Sources: [diffusion/diffusion.py:203-224](), [diffusion/diffusion.py:225-390]()

The shallow diffusion process can be understood in two parts:

1. **Forward Process (Training)**: Adding noise gradually to clean mel-spectrograms following a predefined schedule.
2. **Reverse Process (Inference)**: Starting from a partially noisy mel-spectrogram (at k_step) and progressively denoising it.

The "shallow" aspect comes from not starting the diffusion from pure noise (t=1000) but from a partially noisy state (t=k_step, typically around 100), which preserves more of the original content while still allowing the diffusion model to refine the output.

## Training a Diffusion Model

Before using Shallow Diffusion, you must train a diffusion model specifically for this purpose.

### Prerequisites

- A trained main so-vits-svc model
- Preprocessed dataset with diffusion features
- Properly configured diffusion.yaml file

### Training Process

1. First, ensure you've extracted the necessary features with the `--use_diff` flag:

```
python preprocess_hubert_f0.py --f0_predictor dio --use_diff
```

2. Train the diffusion model:

```
python train_diff.py -c configs/diffusion.yaml
```

The trained diffusion model will be saved in the `logs/44k/diffusion` directory.

### Key Configuration Parameters

In the `diffusion.yaml` file, several parameters control the diffusion model behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `timesteps` | Total diffusion steps | 1000 |
| `k_step_max` | Maximum inference k-step | 1000 |
| `duration` | Training audio slice duration | Varies |
| `batch_size` | Batch size for training | Varies |
| `cache_all_data` | Whether to load all data to memory | false |

Sources: [README.md:294-298]()

## Using Shallow Diffusion for Inference

To use Shallow Diffusion during inference, you need to enable it with specific command-line parameters.

### Command Line Parameters

| Parameter | Description |
|-----------|-------------|
| `--shallow_diffusion` or `-shd` | Enable shallow diffusion (disables NSF_HIFIGAN enhancer) |
| `--diffusion_model_path` or `-dm` | Path to the diffusion model |
| `--diffusion_config_path` or `-dc` | Path to the diffusion config file |
| `--k_step` or `-ks` | Number of diffusion steps to use (default: 100) |
| `--only_diffusion` or `-od` | Use only diffusion model without so-vits model |
| `--second_encoding` or `-se` | Apply additional encoding before diffusion |

### Example Usage

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
                        -n "input.wav" -t 0 -s "speaker_name" \
                        -shd -dm "logs/44k/diffusion/model_500000.pt" \
                        -dc "configs/diffusion.yaml" -ks 100
```

Sources: [README.md:392-398]()

### Optimization Strategies

1. **k_step adjustment**: Lower values of k_step (around 30-50) preserve more of the original conversion but provide less enhancement. Higher values (100-300) apply more diffusion refinement.

2. **Sampling method**: The diffusion implementation supports several sampling methods:
   - `dpm-solver`: Fast, high-quality sampling (recommended)
   - `ddim`: Deterministic sampling
   - `pndm`: Improved ODE-based sampler
   - `unipc`: Unified Predictor-Corrector framework

3. **Speedup parameter**: Controls the trade-off between quality and inference speed. Higher values are faster but potentially lower quality.

Sources: [diffusion/diffusion.py:256-381]()

## Advanced Features

### Second Encoding

The `--second_encoding` option applies an additional encoding to the original audio before shallow diffusion. This feature can sometimes improve results by providing more detailed conditioning information to the diffusion model, but results can vary depending on the specific audio.

### Only Diffusion Mode

The `--only_diffusion` option allows you to bypass the main so-vits-svc model entirely and use just the diffusion model for inference. This is useful for comparing the diffusion model's capabilities or for cases where the diffusion model alone produces better results.

Note: This mode requires that you have trained the entire diffusion model (k_step_max = timesteps) as mentioned in the README:

> **Note: if you do not train the entire diffusion model will not be able to use only_diffusion!**

### Restrictions and Considerations

1. When using shallow diffusion, the NSF_HIFIGAN enhancer will be automatically disabled, as these two enhancement methods should not be used together.

2. The shallow diffusion k_step must be less than or equal to the maximum diffusion k_step (k_step_max) used during training.

Sources: [diffusion/unit2mel.py:141-145]()

## Conclusion

Shallow Diffusion provides an effective way to enhance the quality of voice conversion outputs in so-vits-svc. By applying a controlled amount of diffusion refinement to the mel-spectrograms, it can reduce artifacts and improve the overall naturalness of the converted voice.

The feature requires additional training and inference time but offers a significant quality improvement in many cases, especially for models that might otherwise produce electrical artifacts or unnatural sounds.

---

# Page: Timbre Leakage Control

# Timbre Leakage Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [requirements.txt](requirements.txt)
- [requirements_onnx_encoder.txt](requirements_onnx_encoder.txt)
- [requirements_win.txt](requirements_win.txt)
- [resample.py](resample.py)
- [train_index.py](train_index.py)

</details>



This page explains the timbre leakage control methods in so-vits-svc that help reduce source speaker characteristics in voice conversion outputs. Timbre leakage occurs when the original speaker's voice qualities remain present in the converted output. The system offers two complementary approaches: cluster-based control and feature retrieval, each balancing target speaker similarity with pronunciation clarity.

For information about enhancing audio quality using shallow diffusion, see [Shallow Diffusion](#6.1).
For information about combining multiple speaker characteristics, see [Speaker Mixing](#6.3).

## Understanding Timbre Leakage

Timbre leakage happens when characteristics of the source speaker's voice "leak" into the converted output, creating a hybrid voice rather than an authentic-sounding target voice. This is a common challenge in voice conversion systems.

Both timbre leakage control methods in so-vits-svc help balance two competing objectives:

1. **Target voice authenticity**: Making the output sound more like the target speaker
2. **Articulation quality**: Maintaining clear pronunciation and enunciation

```mermaid
graph LR
    A["Target Voice Authenticity"] <-->|"Trade-off"| B["Articulation Quality"]
    C["Fusion Method"] -->|"Controls Balance"| D["Optimal Balance Point"]
```

Sources: [README.md:415-417](), [README_zh_CN.md:416-418]()

## Comparison of Methods

| Feature | Cluster-based Method | Feature Retrieval |
|---------|---------------------|-------------------|
| Effect on timbre leakage | Reduces leakage | Reduces leakage |
| Pronunciation clarity | May reduce clarity | Better clarity than clustering |
| Training complexity | Low (≈4 min/speaker) | Medium |
| Inference speed | Fast | Slower |
| Model file | `kmeans_10000.pt` | `feature_and_index.pkl` |
| Control parameter | `cluster_infer_ratio` | `cluster_infer_ratio` |

Sources: [README.md:415-446](), [README_zh_CN.md:416-445]()

## Cluster-based Timbre Leakage Control

### Working Principle

The cluster-based method uses K-means clustering to categorize the feature space of the target speaker. During inference, input features are processed to align with these clusters, reducing source speaker characteristics while potentially affecting articulation clarity.

```mermaid
flowchart TD
    A["Hubert Features"] --> B["K-means Clustering\nAlgorithm"]
    B --> C["Speaker Feature\nClusters"]
    C --> D["Save Model:\nkmeans_10000.pt"]
    
    E["Input Audio"] --> F["Feature Extraction"]
    F --> G["Regular Processing Path"]
    F --> H["Clustering Path"]
    G --> I["Fusion Layer"]
    H --> I
    I -->|"cluster_infer_ratio"| J["Output Audio"]
```

Sources: [README.md:415-427](), [README_zh_CN.md:416-428]()

### Training Process

Training a cluster model is computationally inexpensive and straightforward:

1. Complete the standard so-vits-svc preprocessing and model training first
2. Run the clustering training script:
   ```
   python cluster/train_cluster.py
   ```
   
   For GPU acceleration (optional):
   ```
   python cluster/train_cluster.py --gpu
   ```

3. The trained model will be saved to `logs/44k/kmeans_10000.pt`

According to developer experience, training takes approximately 4 minutes per speaker on a 6-core CPU.

Sources: [README.md:419-425](), [README_zh_CN.md:420-426]()

### Inference with Clustering

To use cluster-based timbre leakage control during inference:

1. Specify the cluster model path in your inference command:
   ```
   --cluster_model_path="logs/44k/kmeans_10000.pt"
   ```
   If not specified, the system defaults to `logs/44k/kmeans_10000.pt`

2. Set the clustering ratio parameter:
   ```
   --cluster_infer_ratio=0.5
   ```
   Where:
   - `0.0`: No clustering (clearer articulation, more leakage)
   - `1.0`: Full clustering (less leakage, reduced articulation)
   - `0.5`: Balance point (recommended starting value)

Sources: [README.md:426-427](), [README_zh_CN.md:427-428]()

## Feature Retrieval for Timbre Control

### Working Principle

Feature retrieval builds an index of the target speaker's features and retrieves the closest matches during inference. It typically provides better pronunciation clarity than clustering, but with slower inference speed.

```mermaid
flowchart TD
    A["Preprocessed Dataset"] --> B["Extract Hubert Features"]
    B --> C["Build Feature Index"]
    C --> D["Save Index:\nfeature_and_index.pkl"]
    
    E["Input Audio"] --> F["Feature Extraction"]
    F --> G["Regular Processing Path"]
    F --> H["Feature Retrieval Path"]
    G --> I["Fusion Layer"]
    H --> I
    I -->|"cluster_infer_ratio"| J["Output Audio"]
```

Sources: [README.md:429-431](), [README_zh_CN.md:430-432]()

### Training the Feature Index

To create a feature retrieval index:

1. Complete the standard preprocessing (including hubert and f0 extraction)
2. Run the index training script:
   ```
   python train_index.py -c configs/config.json
   ```

3. The generated index will be saved to `logs/44k/feature_and_index.pkl`

The script loads the speaker definitions from your config file and builds a retrieval index for each speaker in your dataset.

Sources: [README.md:432-440](), [README_zh_CN.md:433-441](), [train_index.py:1-30]()

### Inference with Feature Retrieval

To use feature retrieval during inference:

1. Enable feature retrieval mode:
   ```
   --feature_retrieval
   ```
   This automatically disables clustering mode

2. Specify the feature index path:
   ```
   --cluster_model_path="logs/44k/feature_and_index.pkl"
   ```
   If not specified, the system defaults to `logs/44k/feature_and_index.pkl`

3. Set the retrieval ratio parameter:
   ```
   --cluster_infer_ratio=0.5
   ```
   Where:
   - `0.0`: No feature retrieval (clearer articulation, more leakage)
   - `1.0`: Full feature retrieval (less leakage, potential articulation impact)
   - `0.5`: Balance point (recommended starting value)

Sources: [README.md:441-445](), [README_zh_CN.md:442-445]()

## The Fusion Mechanism

Both timbre leakage control methods use a linear combination approach to balance between processed and unprocessed features:

```mermaid
flowchart LR
    A["Input Features"] --> B["Clustering/Retrieval\nProcessing"]
    A --> C["Standard\nProcessing"]
    B -->|"weight = ratio"| D["Linear Combination"]
    C -->|"weight = (1-ratio)"| D
    D --> E["Output Features"]
```

This fusion approach allows fine-tuning the balance between source elimination and articulation preservation. The `cluster_infer_ratio` parameter controls this balance:

- At `0.0`: Uses 100% standard processing (better articulation)
- At `1.0`: Uses 100% timbre control processing (better voice matching)
- At `0.5`: Equal contribution from both paths

Sources: [README.md:415-417, 426-427, 443-445](), [README_zh_CN.md:416-418, 427-428, 444-445]()

## Practical Usage Tips

1. **Start with a moderate ratio**: Begin with `cluster_infer_ratio=0.5` and adjust based on results.

2. **Method selection**:
   - For faster inference: Use clustering
   - For better articulation: Use feature retrieval

3. **Finding optimal settings**: Convert the same audio sample with different ratio values (0.3, 0.5, 0.7) to find the best setting for your specific voice pair.

4. **Use with other features**: Timbre leakage control can be combined with other so-vits-svc features like f0 prediction, shallow diffusion, and NSF-HiFiGAN enhancement.

Sources: [README.md:382-393](), [README_zh_CN.md:383-394]()

---

# Page: Speaker Mixing

# Speaker Mixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [onnx_export.py](onnx_export.py)
- [onnx_export_old.py](onnx_export_old.py)
- [onnxexport/model_onnx_speaker_mix.py](onnxexport/model_onnx_speaker_mix.py)

</details>



This page documents the Speaker Mixing functionality in so-vits-svc, which allows for combining multiple speaker characteristics to create hybrid or entirely new voice timbres. This feature is particularly useful for creating voices that don't exist in reality or for transitioning between different speaker characteristics during synthesis.

For information about general inference, see [Inference](#5). For timbre leakage control which is another form of voice quality enhancement, see [Timbre Leakage Control](#6.2).

## Overview

Speaker Mixing in so-vits-svc comes in two forms:

1. **Static Speaker Mixing**: Combines multiple speaker models into a single model with fixed mixing ratios
2. **Dynamic Speaker Mixing**: Enables time-varying speaker characteristics during inference

Both approaches allow for creating unique voice characteristics by blending different speakers' timbres, but they operate at different stages of the workflow and serve different purposes.

```mermaid
flowchart LR
    subgraph "Speaker Mixing Types"
        A["Static Speaker Mixing"] --> |"Creates new model"| C["Fixed mixed model"]
        B["Dynamic Speaker Mixing"] --> |"Used during inference"| D["Time-varying voice characteristics"]
    end
    
    C --> E["Inference"]
    D --> E
```

Sources: [README.md:455-487](), [README_zh_CN.md:459-491]()

## Static Speaker Mixing

Static Speaker Mixing allows you to combine multiple trained models into a single model by performing either a convex combination (weighted average that sums to 1) or linear combination of model parameters. This creates a new voice that blends characteristics from multiple speakers.

### Implementation Details

The implementation combines the parameters of multiple speaker models, with each parameter being a weighted combination of the corresponding parameters from the source models. This is done at the model level, not during inference.

```mermaid
flowchart TD
    subgraph "Static Speaker Mixing Process"
        A["Model A Parameters"] 
        B["Model B Parameters"]
        C["Model C Parameters"]
        
        A --> |"Weight α"| D["Parameter Combination"]
        B --> |"Weight β"| D
        C --> |"Weight γ"| D
        
        D --> E["Mixed Model Parameters"]
        E --> F["Save as output.pth"]
    end
    
    subgraph "Combination Modes"
        G["Convex Mode"] --> |"Applies Softmax"| H["Weights sum to 1"]
        I["Linear Mode"] --> |"Direct weighting"| J["No constraint on weights"]
    end
```

Sources: [README.md:455-475](), [README_zh_CN.md:459-475]()

### Usage Constraints

When using Static Speaker Mixing, keep these important limitations in mind:

1. It's primarily designed for single-speaker models
2. If using multi-speaker models, ensure all models have the same number of speakers
3. The `model` fields in the config.json of all models must be identical
4. Clustering models will not function after mixing
5. Mixing ratios are typically between 0-100, though other values can be used
6. The resulting mixed model will be saved as `output.pth` in the project root directory

### Combination Modes

Static Speaker Mixing supports two combination modes:

1. **Convex Combination**: Uses Softmax to ensure all mixing ratios sum to 1
2. **Linear Combination**: Uses the raw mixing ratios without normalization, which can lead to unexpected results

Sources: [README.md:465-475](), [README_zh_CN.md:468-475]()

## Dynamic Speaker Mixing

Dynamic Speaker Mixing allows you to vary the speaker characteristics over time during inference, enabling smooth transitions between different speakers' voices or creating time-varying hybrid voices.

### Implementation Details

Unlike Static Speaker Mixing which creates a new model, Dynamic Speaker Mixing happens during inference by blending speaker embeddings with time-varying weights. The SynthesizerTrn model has special handling for this in its forward pass.

```mermaid
flowchart LR
    subgraph "Dynamic Speaker Mixing Pipeline"
        A["Input Audio"] --> B["Feature Extraction"]
        B --> C["SynthesizerTrn Model"]
        
        D["Speaker Mixing Track"] --> E["Time-varying Speaker Weights"]
        E --> C
        
        C --> F["Time-varying Speaker Embedding"]
        F --> G["Voice Conversion"]
        G --> H["Output Audio"]
    end
```

Sources: [README.md:477-489](), [README_zh_CN.md:479-491]()

### Mixing Track Format

The Dynamic Speaker Mixing track uses a specific format to define how speaker characteristics change over time:

```
Role ID: [[Start time 1, End time 1, Start value 1, End value 1], [Start time 2, End time 2, Start value 2, End value 2], ...]
```

Where:
- Time values range from 0 (beginning) to 1 (end)
- Start time of a segment must equal the end time of the previous segment
- First segment must start at 0, last segment must end at 1
- All roles (speakers) must be specified, unused speakers use `[[0., 1., 0., 0.]]`
- Values represent mixing weights that change linearly from start to end within each time segment

The system automatically ensures that the weights form a valid convex combination (sum to 1) at each point in time.

```mermaid
graph TD
    subgraph "Dynamic Speaker Mixing Specification"
        A["Speaker A: [[0.0, 0.5, 1.0, 0.0], [0.5, 1.0, 0.0, 0.5]]"]
        B["Speaker B: [[0.0, 0.5, 0.0, 1.0], [0.5, 1.0, 1.0, 0.5]]"]
        C["Speaker C: [[0.0, 1.0, 0.0, 0.0]]"]
    end
    
    subgraph "Resulting Mixing Profile"
        D["Time axis (0.0 to 1.0)"]
        
        E["Start (t=0.0):<br>A: 100%<br>B: 0%<br>C: 0%"]
        F["Middle (t=0.5):<br>A: 0%<br>B: 100%<br>C: 0%"]
        G["End (t=1.0):<br>A: 50%<br>B: 50%<br>C: 0%"]
        
        E -->|"Linear transition"| F
        F -->|"Linear transition"| G
    end
```

Sources: [README.md:481-487](), [README_zh_CN.md:483-489]()

### Enabling Dynamic Speaker Mixing

To use Dynamic Speaker Mixing during inference, add the `--use_spk_mix` parameter to the command:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "speaker_name" --use_spk_mix
```

Sources: [README.md:489](), [README_zh_CN.md:491]()

## Technical Implementation

### Speaker Mixing in Model Architecture

The SynthesizerTrn class implements speaker mixing through a specialized handling of speaker embeddings in its forward pass.

```mermaid
flowchart TD
    subgraph "SynthesizerTrn Forward Pass with Speaker Mixing"
        A["Input Features"] --> B["Model Processing"]
        
        C["Speaker IDs/Weights"] --> D{"export_mix?"}
        
        D -->|"Yes (Speaker Mixing)"| E["Reshape weights<br>g.reshape(...)"]
        D -->|"No (Standard)"| F["Standard speaker embedding<br>emb_g(g).transpose(1,2)"]
        
        E --> G["Apply speaker map<br>g * speaker_map"]
        G --> H["Sum across speakers<br>torch.sum(g, dim=1)"]
        H --> I["Transpose dimensions<br>transpose(0,-1).transpose(0,-2)"]
        
        I --> J["Apply to model processing"]
        F --> J
        
        J --> K["Generate output audio"]
    end
```

Sources: [onnxexport/model_onnx_speaker_mix.py:324-347]()

### Key Functions for Speaker Mixing

1. `export_chara_mix`: Prepares the model for speaker mixing by creating a map of speaker embeddings:

```python
def export_chara_mix(self, speakers_mix):
    self.speaker_map = torch.zeros((len(speakers_mix), 1, 1, self.gin_channels))
    i = 0
    for key in speakers_mix.keys():
        spkidx = speakers_mix[key]
        self.speaker_map[i] = self.emb_g(torch.LongTensor([[spkidx]]))
        i = i + 1
    self.speaker_map = self.speaker_map.unsqueeze(0)
    self.export_mix = True
```

2. Speaker mixing logic in the `forward` method:

```python
if self.export_mix:   # [N, S]  *  [S, B, 1, H]
    g = g.reshape((g.shape[0], g.shape[1], 1, 1, 1))  # [N, S, B, 1, 1]
    g = g * self.speaker_map  # [N, S, B, 1, H]
    g = torch.sum(g, dim=1) # [N, 1, B, 1, H]
    g = g.transpose(0, -1).transpose(0, -2).squeeze(0) # [B, H, N]
else:
    if g.dim() == 1:
        g = g.unsqueeze(0)
    g = self.emb_g(g).transpose(1, 2)
```

Sources: [onnxexport/model_onnx_speaker_mix.py:324-347]()

### ONNX Export for Speaker Mixing

The project includes functionality to export models with speaker mixing capabilities to ONNX format. This is implemented in the `onnx_export.py` script, which:

1. Creates a test tensor for speaker mixing weights
2. Calls `export_chara_mix` to prepare the model
3. Sets up appropriate dynamic axes for ONNX export
4. Exports the model with speaker mixing support

```mermaid
flowchart LR
    subgraph "ONNX Export Process with Speaker Mixing"
        A["Load Model"] --> B["Check if multiple speakers"]
        B -->|"Yes"| C["Create equal mixing ratios<br>spk_mix = [1/n, 1/n, ...]"]
        B -->|"No"| D["Standard export<br>test_sid = LongTensor([0])"]
        
        C --> E["Call export_chara_mix<br>SVCVITS.export_chara_mix(hps.spk)"]
        E --> F["Prepare test input<br>test_sid.repeat(num_frames, 1)"]
        
        F --> G["Export to ONNX<br>torch.onnx.export()"]
        D --> G
        
        G --> H["Generate MoeVS Config<br>with CharaMix: true/false"]
    end
```

Sources: [onnx_export.py:11-144]()

## Practical Applications

### When to Use Static vs. Dynamic Speaker Mixing

- **Static Speaker Mixing**: Best for creating a consistent hybrid voice that will be used repeatedly
- **Dynamic Speaker Mixing**: Ideal for creative applications where voice characteristics need to change during a single utterance

### Example Scenarios

1. **Character Voice Creation**: Create a distinctive voice by mixing characteristics from multiple voice actors
2. **Voice Morphing**: Gradually transform one voice into another during a performance
3. **Emotion Transitions**: Blend between different emotional tones by mixing speaker models trained on different emotions
4. **Gender Continuum**: Create voices with varying degrees of perceived gender characteristics

## Troubleshooting

When working with Speaker Mixing, keep these potential issues in mind:

1. **Model Compatibility**: Ensure all models being mixed have the same architecture and parameter count
2. **Weight Balancing**: In static mixing, extreme weight values may produce unexpected results
3. **Time Specification**: In dynamic mixing, ensure all time points are properly connected and time ranges from 0 to 1
4. **Performance Impact**: Dynamic speaker mixing may increase inference time slightly

Sources: [README.md:455-489](), [README_zh_CN.md:459-491]()

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This page documents the core model components used in the so-vits-svc system. It provides a technical overview of the speech encoders, F0 predictors, vocoders, and synthesis models that form the backbone of the singing voice conversion system. For information about data preparation, see [Data Preparation](#3), and for inference, see [Inference](#5).

## Overview

The so-vits-svc framework consists of several interconnected model components that work together to perform singing voice conversion. The system is designed with a modular architecture that allows for flexibility in component selection and configuration.

```mermaid
graph TD
    subgraph "Speech Encoders"
        ContentVec["ContentVec\n(vec768l12/vec256l9)"]
        HubertSoft["HubertSoft"]
        WhisperPPG["Whisper-PPG"]
        CNHubert["CNHubertLarge"]
        DPHubert["DPHubert"]
        WavLM["WavLMBase+"]
    end

    subgraph "F0 Predictors"
        Crepe["CREPE"]
        PM["Parselmouth (PM)"]
        Dio["DIO"]
        Harvest["Harvest"]
        RMVPE["RMVPE"]
        FCPE["FCPE"]
    end

    subgraph "Core Model"
        SynthTrn["SynthesizerTrn"]
        Flow["Flow Module\n(ResidualCouplingBlock)"]
        DiscrimP["MultiPeriodDiscriminator"]
        F0Dec["F0 Decoder (Optional)"]
    end

    subgraph "Vocoders"
        HIFIGAN["NSF-HIFIGAN"]
        SnakeHIFIGAN["NSF-Snake-HIFIGAN"]
    end

    AudioFeatures["Audio Features\n(Extracted Content, F0, etc.)"]
    ConvertedAudio["Converted Audio"]

    AudioFeatures --> SpeechEncoders
    SpeechEncoders --> SynthTrn
    AudioFeatures --> F0Pred
    F0Pred --> SynthTrn
    SynthTrn --> |Training| DiscrimP
    SynthTrn --> |Includes| Flow
    SynthTrn --> |Optional| F0Dec
    SynthTrn --> ConvertedAudio
    Vocoders --> SynthTrn
```

Sources: [README.md:45-60](), [README.md:127-141]()

## Speech Encoders

Speech encoders extract content information from the source audio while trying to discard speaker identity information. The system supports multiple speech encoder options:

| Encoder | File Path | Pretrained Model | Description |
|---------|-----------|------------------|-------------|
| ContentVec | `modules/contentvec.py` | checkpoint_best_legacy_500.pt | Extracts either 768-dim or 256-dim features from the 12th or 9th layer |
| HubertSoft | `modules/hubert_model.py` | hubert-soft-0d54a1f4.pt | A soft content encoder that extracts speech features |
| Whisper-PPG | `modules/whisper.py` | medium.pt or large-v2.pt | Based on OpenAI's Whisper model for speech recognition |
| CNHubertLarge | `modules/cnhubertlarge.py` | chinese-hubert-large-fairseq-ckpt.pt | Chinese variant of Hubert |
| DPHubert | `modules/dphubert.py` | DPHuBERT-sp0.75.pth | Distilled and pruned Hubert model |
| WavLMBase+ | `modules/wavlmbaseplusmodel.py` | WavLM-Base+.pt | WavLM speech encoder variant |

Speech encoders can be specified in the configuration file through the `speech_encoder` parameter. For 4.0 models, you need to add it to the config as follows:

```json
"model": {
  ...
  "ssl_dim": 256,
  "n_speakers": 200,
  "speech_encoder": "vec256l9"
}
```

Sources: [README.md:82-126](), [README.md:62-70]()

## F0 Predictors

F0 predictors extract or predict the fundamental frequency (pitch) information from audio. The system supports several F0 prediction algorithms:

| Predictor | File Path | Type | Description |
|-----------|-----------|------|-------------|
| Crepe | `modules/F0Predictor/CrepeF0Predictor.py` | Deep Learning | CNN-based pitch estimation with high accuracy but slower performance |
| Parselmouth (PM) | `modules/F0Predictor/ParselMouthF0Predictor.py` | Signal Processing | Python interface to Praat with good balance of speed and accuracy |
| Dio | `modules/F0Predictor/DioF0Predictor.py` | Signal Processing | Fast and reliable F0 estimation from the World vocoder |
| Harvest | `modules/F0Predictor/HarvestF0Predictor.py` | Signal Processing | High-performance F0 estimator from the World vocoder |
| RMVPE | `modules/F0Predictor/RMVPEF0Predictor.py` | Deep Learning | Robust model for vocal pitch estimation in polyphonic music |
| FCPE | `modules/F0Predictor/FCPEF0Predictor.py` | Deep Learning | Fast Context-based Pitch Estimator for real-time applications |

F0 predictors are selected during preprocessing with the `--f0_predictor` parameter and during inference. They can significantly impact the quality of pitch tracking and ultimately the vocal conversion result.

```mermaid
flowchart LR
    AudioInput["Input Audio"] --> F0Extractor["F0 Extractor"]
    
    subgraph "F0 Prediction Options"
        Crepe["CREPE\n(Deep Learning)"]
        PM["Parselmouth\n(Signal Processing)"]
        Dio["DIO\n(Signal Processing)"]
        Harvest["Harvest\n(Signal Processing)"]
        RMVPE["RMVPE\n(Deep Learning)"]
        FCPE["FCPE\n(Deep Learning)"]
    end
    
    F0Extractor --> |"Select one"| F0Prediction["F0 Prediction Options"]
    F0Prediction --> F0["F0 Values"]
    F0 --> SynthesizerTrn["SynthesizerTrn"]
```

Sources: [README.md:174-193](), [README.md:314-327]()

## Vocoders

Vocoders are responsible for synthesizing audio waveforms from acoustic features. The system uses NSF-HiFiGAN variants:

| Vocoder | File Path | Description |
|---------|-----------|-------------|
| NSF-HIFIGAN | `modules/nsf_hifigan/` | Neural source-filter based HiFiGAN vocoder with enhanced harmonic generation |
| NSF-Snake-HIFIGAN | `modules/nsf_hifigan/` | NSF-HiFiGAN with Snake activation functions for better periodic function learning |

The vocoder is specified in the configuration file through the `vocoder_name` parameter:

```json
"vocoder_name": "nsf-hifigan"
```

The NSF-HiFiGAN vocoder addresses the issue of sound interruption that was present in the original VITS model, making it more suitable for singing voice conversion.

Sources: [README.md:48-49](), [README.md:159-171](), [README.md:285-310]()

## Core Synthesis Model

### SynthesizerTrn

The SynthesizerTrn is the main model responsible for voice conversion. It adapts the VITS architecture to accept speech features (instead of text) along with F0 information.

```mermaid
graph TD
    subgraph "SynthesizerTrn"
        ContentInput["Content Input\n(Speech Encoder Features)"] --> PosteriorEncoder["Posterior Encoder"]
        F0Input["F0 Input"] --> F0["F0 Embedding"]
        SpeakerID["Speaker ID"] --> SpeakerEmbed["Speaker Embedding"]
        
        PosteriorEncoder --> |"z_p (Posterior)"| KL["KL Divergence"]
        PriorEncoder["Prior Encoder"] --> |"z_p (Prior)"| KL
        
        KL --> |"z (Latent)"| Flow["Flow Module"]
        F0 --> Flow
        SpeakerEmbed --> Flow
        
        Flow --> Decoder["Decoder"]
        Decoder --> |"Mel-Spectrogram"| Vocoder["NSF-HiFiGAN"]
        Vocoder --> Audio["Audio Output"]
    end
    
    DiscrimP["MultiPeriodDiscriminator"] --> |"Training Loss"| SynthesizerTrn
```

The SynthesizerTrn is implemented in `modules/models.py` and consists of several components:

1. **Posterior Encoder**: Encodes the input features into a latent representation
2. **Prior Encoder**: Encodes the conditioning information for the prior distribution
3. **Flow Module**: Transforms the latent representation based on F0 and speaker information
4. **Decoder**: Generates a mel-spectrogram from the transformed latent
5. **Vocoder**: Converts the mel-spectrogram to audio waveform

Sources: [README.md:45-49]()

### Flow Module

The Flow module is a key component in the SynthesizerTrn that helps transform the latent representation. It uses either:

- **ResidualCouplingBlock**: Standard coupling blocks implementation
- **TransformerCouplingBlock**: Alternative implementation using transformer architecture

The Flow module is responsible for disentangling the content information from speaker and pitch information, allowing for effective voice conversion.

### Multi-Period Discriminator

The MultiPeriodDiscriminator is used during training to distinguish between real and generated audio. It analyzes the audio signal at different periods, helping the generator (SynthesizerTrn) produce more realistic outputs.

This discriminator is implemented in `modules/discriminator.py` and is only active during the training phase.

## F0 Prediction and Control

### F0 Decoder

The F0 Decoder is an optional component that can predict F0 values from content features during inference, enabling automatic pitch prediction for speech conversion. This can be enabled with `auto_predict_f0` but is not recommended for singing voice conversion as it can cause pitch issues.

```mermaid
flowchart LR
    subgraph "F0 Control Options"
        ExternalF0["External F0\n(From F0 Predictor)"]
        AutoF0["Automatic F0\n(From F0 Decoder)"]
    end
    
    ContentFeatures["Content Features"] --> AutoF0
    SourceAudio["Source Audio"] --> ExternalF0
    
    ExternalF0 --> |"Manual Control\n(Recommended for Singing)"| F0
    AutoF0 --> |"Automatic\n(Speech Only)"| F0
    
    F0["Final F0 Values"] --> SynthesizerTrn["SynthesizerTrn"]
```

The model can be configured to adjust pitch through the `-t` or `--trans` parameter during inference, which shifts the F0 values by a specified number of semitones.

Sources: [README.md:379-386]()

## Enhancement Techniques

### Shallow Diffusion

Shallow diffusion is an optional post-processing technique that can improve sound quality by reducing artifacts. It applies a diffusion model to refine the output from the SynthesizerTrn model.

```mermaid
flowchart LR
    subgraph "SVC Pipeline with Shallow Diffusion"
        Input["Input Audio"] --> Features["Feature Extraction"]
        Features --> SynthTrn["SynthesizerTrn"]
        SynthTrn --> |"Initial Output"| Diffusion["Shallow Diffusion Model"]
        Diffusion --> |"Refined Output"| FinalAudio["Final Audio"]
    end
```

The shallow diffusion model is trained separately using `train_diff.py` and requires the following configurations:

- Diffusion model path (`--diffusion_model_path`)
- Diffusion config path (`--diffusion_config_path`)
- Number of diffusion steps (`--k_step`)

Enabling shallow diffusion during inference is done with the `--shallow_diffusion` flag.

Sources: [README.md:72-74](), [README.md:356-362](), [README.md:395-400]()

### NSF-HIFIGAN Enhancer

The NSF-HIFIGAN enhancer is an alternative enhancement option that can improve the quality of generated audio, especially for models trained on limited data. It applies additional processing to refine the output.

This enhancer can be enabled with the `--enhance` flag during inference but is mutually exclusive with shallow diffusion (if shallow diffusion is enabled, NSF-HIFIGAN enhancement is disabled).

Sources: [README.md:389]()

## Timbre Control Techniques

### Clustering Model

The clustering model is an optional technique to reduce timbre leakage and improve speaker similarity. It uses K-means clustering on the extracted features to create speaker-specific clusters.

```mermaid
flowchart LR
    SrcFeatures["Source Features"] --> |"Without Clustering"| DirectPath["Direct Path"]
    SrcFeatures --> ClusterModel["K-means Cluster Model"]
    ClusterModel --> |"Clustered Features"| ClusterPath["Cluster Path"]
    
    DirectPath --> |"1-ratio"| MixRate["Mixing Ratio"]
    ClusterPath --> |"ratio"| MixRate
    
    MixRate --> |"Mixed Features"| SynthTrn["SynthesizerTrn"]
```

The clustering model is trained with `cluster/train_cluster.py` and applied during inference with:
- Cluster model path (`--cluster_model_path`)
- Cluster inference ratio (`--cluster_infer_ratio`)

Sources: [README.md:415-427]()

### Feature Retrieval

Feature retrieval is an alternative to clustering that uses nearest neighbor search to retrieve similar features from the training dataset, which can reduce timbre leakage while maintaining better pronunciation clarity.

The feature retrieval system is trained with `train_index.py` and applied during inference with:
- Feature retrieval flag (`--feature_retrieval`)
- Feature index path (`--cluster_model_path`)
- Feature retrieval ratio (`--cluster_infer_ratio`)

Sources: [README.md:429-445]()

## Speaker Mixing

The system supports two types of speaker mixing:

### Static Speaker Mixing

This functionality allows combining multiple models into a single model through a convex or linear combination of model parameters. This creates mixed voices that don't exist in reality.

### Dynamic Speaker Mixing

Dynamic speaker mixing allows changing the speaker mix during conversion according to a timeline. It can create gradual transitions between different speakers.

Speaker mixing is enabled during inference with the `--use_spk_mix` flag and configured through a mixing timeline that specifies the blend ratios at different points in time.

Sources: [README.md:461-491]()

## Model Configuration

All model components are configured through JSON configuration files. The main configuration file (`config.json`) specifies the model architecture, training parameters, and component selection.

Key configuration parameters include:
- `speech_encoder`: Specifies which speech encoder to use
- `vocoder_name`: Specifies which vocoder to use
- `ssl_dim`: Dimension of the speech encoder features
- `n_speakers`: Number of speakers the model can support

The diffusion model has its own configuration file (`diffusion.yaml`) with parameters like:
- `timesteps`: Total number of diffusion steps
- `k_step_max`: Maximum diffusion steps for training

Sources: [README.md:278-304]()

## Model Export and Deployment

The trained models can be exported to ONNX format for deployment in various environments using `onnx_export.py`. This creates optimized models that can be used for real-time applications.

Before deployment, models can be compressed using `compress_model.py` to remove training-specific information, reducing the model size by approximately 2/3.

Sources: [README.md:494-504](), [README.md:447-457]()

---

# Page: SynthesizerTrn

# SynthesizerTrn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs_template/config_tiny_template.json](configs_template/config_tiny_template.json)
- [modules/attentions.py](modules/attentions.py)
- [modules/modules.py](modules/modules.py)

</details>



This document provides technical documentation for the `SynthesizerTrn` model, which is the core synthesizer component in the so-vits-svc voice conversion system. The `SynthesizerTrn` model is responsible for transforming input representations into high-quality audio output, serving as the backbone of the voice conversion process.

For information about how this model is trained, see [Main Model Training](#4.1). For details about how it's used during inference, see [Inference](#5).

## 1. Model Overview

`SynthesizerTrn` is a transformer-based neural network synthesizer that converts content features (extracted from source audio) into target voice characteristics. It combines elements from both VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) and SoftVC approaches, optimized specifically for singing voice conversion.

```mermaid
graph TD
    subgraph "SynthesizerTrn Model"
        direction TB
        Input["Input Features\n(Hubert embeddings, F0, etc)"] --> Encoder["Text Encoder"]
        Encoder --> FlowModules["Flow Modules\n(ResidualCouplingBlock/TransformerCouplingBlock)"]
        
        FlowModules --> Decoder["Decoder"]
        F0["Optional F0 Decoder"] -.-> Decoder
        Decoder --> HIFIGAN["NSF-HIFIGAN Vocoder"]
        HIFIGAN --> Output["Generated Audio"]
        
        subgraph "Components"
            direction TB
            Attention["Multi-Head Attention"]
            FFN["Feed-Forward Networks"]
            WaveNet["WaveNet Modules"]
            Conv["Convolutional Layers"]
        end
    end

    SpeakerEmb["Speaker Embeddings"] --> Encoder
    SpeakerEmb --> Decoder
    VolEmb["Volume Embeddings (Optional)"] -.-> Decoder
```

Sources: Inferred from system architecture diagrams and configuration files.

## 2. Key Capabilities

The `SynthesizerTrn` model:

1. Processes content features (derived from Hubert or similar speech encoders)
2. Handles F0 (pitch) information for melodic accuracy
3. Incorporates speaker identity information
4. Optionally processes volume information
5. Generates high-quality audio through an integrated vocoder component

## 3. Core Components

### 3.1 Flow-based Modules

The model utilizes two main types of coupling layers for its flow-based components:

1. **ResidualCouplingLayer**: A coupling layer using WaveNet architecture for transformations.
2. **TransformerCouplingLayer**: A coupling layer using transformer architecture for transformations.

These components implement normalizing flows, which are invertible transformations that allow the model to convert between latent representations and output features.

```mermaid
graph LR
    subgraph "Coupling Layer Operations"
        direction TB
        Input["Input x"] --> Split["Split into x₀, x₁"]
        Split --> Transform["Transform x₁ using x₀"]
        Transform --> Combine["Combine to form output"]
        Combine --> Output["Output x'"]
        
        subgraph "Forward Pass"
            direction LR
            FwdCalc["x₁' = μ(x₀) + x₁ * exp(log_σ(x₀))"]
        end
        
        subgraph "Inverse Pass"
            direction LR
            InvCalc["x₁ = (x₁' - μ(x₀)) * exp(-log_σ(x₀))"]
        end
    end
```

Sources: [modules/modules.py:260-356]()

### 3.2 WaveNet Module

The WaveNet module is a dilated convolutional network used for modeling sequential data, particularly in the ResidualCouplingLayer implementation.

Key aspects:
- Uses dilated convolutions for increasing receptive field
- Employs skip connections for efficient gradient flow
- Combines tanh and sigmoid activations (gated activation)
- Supports conditional inputs for speaker or other conditioning signals

Sources: [modules/modules.py:73-147]()

### 3.3 Transformer Components

The model includes transformer-based components that leverage self-attention mechanisms for capturing long-range dependencies:

- **Multi-Head Attention**: Allows the model to attend to different parts of the input sequence
- **Feed-Forward Networks**: Process the attended features
- **Layer Normalization**: Stabilizes the training process

Sources: [modules/attentions.py:12-70](), [modules/attentions.py:161-316]()

## 4. Configuration Parameters

The `SynthesizerTrn` model is highly configurable through various parameters specified in the configuration file. Here are the key parameters:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Network Size | `hidden_channels`, `inter_channels`, `filter_channels` | Controls the size and capacity of the model |
| Architecture | `n_layers`, `n_heads`, `kernel_size` | Defines the structure of transformer components |
| Residual Blocks | `resblock`, `resblock_kernel_sizes`, `resblock_dilation_sizes` | Configures the residual convolutional blocks |
| Upsampling | `upsample_rates`, `upsample_initial_channel`, `upsample_kernel_sizes` | Controls the audio generation process |
| Flow Components | `n_flow_layer`, `n_layers_trans_flow`, `use_transformer_flow` | Configures the normalizing flow components |
| Integration | `speech_encoder`, `vocoder_name`, `gin_channels` | Specifies integration with other components |
| Features | `speaker_embedding`, `vol_embedding`, `use_automatic_f0_prediction` | Enables or disables optional features |

Example configuration:

```json
"model": {
  "inter_channels": 192,
  "hidden_channels": 192,
  "filter_channels": 512,
  "n_heads": 2,
  "n_layers": 6,
  "kernel_size": 3,
  "p_dropout": 0.1,
  "resblock": "1",
  "resblock_kernel_sizes": [3,7,11],
  "resblock_dilation_sizes": [[1,3,5], [1,3,5], [1,3,5]],
  "upsample_rates": [8, 8, 2, 2, 2],
  "upsample_initial_channel": 400,
  "upsample_kernel_sizes": [16,16, 4, 4, 4],
  "n_layers_q": 3,
  "n_layers_trans_flow": 3,
  "n_flow_layer": 4,
  "use_spectral_norm": false,
  "gin_channels": 768,
  "ssl_dim": 768,
  "n_speakers": 200,
  "vocoder_name":"nsf-hifigan",
  "speech_encoder":"vec768l12",
  "speaker_embedding":false,
  "vol_embedding":false,
  "use_depthwise_conv":true,
  "flow_share_parameter": true,
  "use_automatic_f0_prediction": true,
  "use_transformer_flow": false
}
```

Sources: [configs_template/config_tiny_template.json:42-70]()

## 5. Data Flow

The following diagram illustrates the data flow through the `SynthesizerTrn` model during inference:

```mermaid
sequenceDiagram
    participant Input as Input Features
    participant Enc as Encoder
    participant Flow as Flow Modules
    participant Dec as Decoder
    participant Voc as NSF-HIFIGAN Vocoder
    participant Output as Generated Audio
    
    Input->>Enc: Hubert features
    Note over Input,Enc: ContentVec/HubertSoft features
    
    Input->>Enc: F0 (pitch)
    Note over Input,Enc: From CREPE, Parselmouth, etc.
    
    Input->>Enc: Speaker ID/Embedding
    
    Enc->>Flow: Encoded features
    Note over Flow: Normalizing flow transformation
    
    alt use_automatic_f0_prediction=true
        Flow->>Dec: Transformed features + Predicted F0
    else use_automatic_f0_prediction=false
        Flow->>Dec: Transformed features + Original F0
    end
    
    alt vol_embedding=true
        Input->>Dec: Volume information
    end
    
    Dec->>Voc: Mel-spectrogram
    Voc->>Output: Waveform
```

Sources: Inferred from system architecture diagrams

## 6. ResBlock Implementation

The `SynthesizerTrn` model uses residual blocks for its convolutional components, with two main variants:

1. **ResBlock1**: Uses three dilated convolutions followed by non-dilated convolutions
2. **ResBlock2**: A lighter version with only two dilated convolutions

These blocks incorporate LeakyReLU activations and skip connections to enable effective gradient flow during training.

```mermaid
graph TD
    subgraph "ResBlock Architecture"
        Input["Input"] --> LeakyReLU1["LeakyReLU"]
        LeakyReLU1 --> DilatedConv1["Dilated Conv"]
        DilatedConv1 --> LeakyReLU2["LeakyReLU"]
        LeakyReLU2 --> Conv1["Conv 1×1"]
        Input --> Add1["+ (Add)"]
        Conv1 --> Add1
        Add1 --> Output["Output"]
        
        style Input fill:none,stroke:#333
        style Output fill:none,stroke:#333
    end
```

Sources: [modules/modules.py:149-218]()

## 7. Integration with Other Components

The `SynthesizerTrn` model integrates with other key components in the so-vits-svc system:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| Speech Encoders | Input processing | Provides content features (HubertSoft, ContentVec, etc.) |
| F0 Predictors | Input processing | Supplies pitch information (CREPE, Parselmouth, etc.) |
| NSF-HIFIGAN | Output generation | Converts model output to waveform |
| Diffusion Model | Post-processing | Optional enhancement of generated audio |
| Cluster Model | Feature control | Optional timbre control |

## 8. Model Training Process

During training, the `SynthesizerTrn` model:

1. Takes content features, F0, and speaker information as input
2. Processes through encoder, flow, and decoder components
3. Generates audio using the integrated vocoder
4. Computes losses using:
   - Mel-spectrogram reconstruction loss
   - KL divergence loss (for variational components)
   - Adversarial losses from discriminator feedback

Key training parameters are specified in the configuration file, including:
- Learning rate and schedule
- Batch size
- Loss weights
- Training segment size

```json
"train": {
  "learning_rate": 0.0001,
  "betas": [0.8, 0.99],
  "lr_decay": 0.999875,
  "segment_size": 10240,
  "c_mel": 45,
  "c_kl": 1.0
}
```

Sources: [configs_template/config_tiny_template.json:2-27]()

## 9. Conclusion

The `SynthesizerTrn` serves as the central model in the so-vits-svc system, transforming content features into high-quality voice conversions. Its architecture combines elements from transformers, flow-based models, and WaveNet-style components to achieve effective voice conversion with particular emphasis on singing voice characteristics.

The model's modular design allows for:
- Flexible configuration of model capacity
- Optional features like automatic F0 prediction
- Integration with various speech encoders and F0 predictors
- Adaptation to different voice conversion requirements

For information on how to train this model with your own data, refer to [Main Model Training](#4.1).

---

# Page: F0 Predictors

# F0 Predictors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/F0Predictor/CrepeF0Predictor.py](modules/F0Predictor/CrepeF0Predictor.py)
- [modules/F0Predictor/DioF0Predictor.py](modules/F0Predictor/DioF0Predictor.py)
- [modules/F0Predictor/FCPEF0Predictor.py](modules/F0Predictor/FCPEF0Predictor.py)
- [modules/F0Predictor/HarvestF0Predictor.py](modules/F0Predictor/HarvestF0Predictor.py)
- [modules/F0Predictor/PMF0Predictor.py](modules/F0Predictor/PMF0Predictor.py)
- [modules/F0Predictor/RMVPEF0Predictor.py](modules/F0Predictor/RMVPEF0Predictor.py)
- [modules/F0Predictor/crepe.py](modules/F0Predictor/crepe.py)
- [modules/F0Predictor/fcpe/__init__.py](modules/F0Predictor/fcpe/__init__.py)
- [modules/F0Predictor/fcpe/model.py](modules/F0Predictor/fcpe/model.py)
- [modules/F0Predictor/fcpe/nvSTFT.py](modules/F0Predictor/fcpe/nvSTFT.py)
- [modules/F0Predictor/fcpe/pcmer.py](modules/F0Predictor/fcpe/pcmer.py)

</details>



This page documents the fundamental frequency (F0) predictors available in the so-vits-svc system. F0 predictors are essential components responsible for extracting pitch information from audio signals, which is critical for accurate singing voice conversion.

For information about how F0 is used in the overall conversion process, see [Voice Conversion Process Flow](#5.1).

## What is F0?

F0 (fundamental frequency) represents the perceived pitch of a sound. In singing voice conversion, accurate F0 extraction is crucial for maintaining the correct melody while changing the timbre of the voice. The so-vits-svc system provides multiple F0 prediction algorithms with different characteristics, allowing users to choose the most appropriate method for their specific needs.

## F0 Predictor Architecture

The so-vits-svc system implements various F0 predictors through a common interface defined in the `F0Predictor` base class. Each implementation offers different trade-offs between accuracy, speed, and robustness.

```mermaid
classDiagram
    class F0Predictor {
        +compute_f0(wav, p_len)
        +compute_f0_uv(wav, p_len)
    }
    F0Predictor <|-- PMF0Predictor
    F0Predictor <|-- DioF0Predictor
    F0Predictor <|-- HarvestF0Predictor
    F0Predictor <|-- CrepeF0Predictor
    F0Predictor <|-- RMVPEF0Predictor
    F0Predictor <|-- FCPEF0Predictor
    
    class PMF0Predictor {
        +name: "pm"
        +interpolate_f0()
        +compute_f0()
        +compute_f0_uv()
    }
    
    class DioF0Predictor {
        +name: "dio"
        +interpolate_f0()
        +compute_f0()
        +compute_f0_uv()
    }
    
    class HarvestF0Predictor {
        +name: "harvest"
        +interpolate_f0()
        +compute_f0()
        +compute_f0_uv()
    }
    
    class CrepeF0Predictor {
        +name: "crepe"
        +F0Creper: CrepePitchExtractor
        +compute_f0()
        +compute_f0_uv()
    }
    
    class RMVPEF0Predictor {
        +name: "rmvpe"
        +rmvpe: RMVPE
        +post_process()
        +compute_f0()
        +compute_f0_uv()
    }
    
    class FCPEF0Predictor {
        +name: "fcpe"
        +fcpe: FCPEInfer
        +post_process()
        +compute_f0()
        +compute_f0_uv()
    }
```

Sources: [modules/F0Predictor/PMF0Predictor.py:7-13](), [modules/F0Predictor/DioF0Predictor.py:7-13](), [modules/F0Predictor/HarvestF0Predictor.py:7-13](), [modules/F0Predictor/CrepeF0Predictor.py:7-16](), [modules/F0Predictor/RMVPEF0Predictor.py:12-25](), [modules/F0Predictor/FCPEF0Predictor.py:12-26]()

## F0 Extraction Process

All F0 predictors follow a similar extraction process, with variations in their core algorithms:

```mermaid
flowchart LR
    A["Audio Input"] --> B["Raw F0 Extraction"]
    B --> C["F0 Interpolation"]
    C --> D["F0 Resizing"]
    D --> E["F0 Output"]
    
    subgraph "Algorithm-specific"
        B
    end
    
    subgraph "Common Processing"
        C
        D
    end
```

Sources: [modules/F0Predictor/PMF0Predictor.py:40-55](), [modules/F0Predictor/DioF0Predictor.py:46-59](), [modules/F0Predictor/HarvestF0Predictor.py:45-56]()

## Available F0 Predictors

The so-vits-svc system provides six F0 prediction algorithms, categorized into two main groups:

### Traditional Signal Processing Based

#### 1. PMF0Predictor (Parselmouth)

Utilizes the Parselmouth library, which is a Python interface for Praat, a well-established tool for speech analysis.

- **Implementation**: Uses Praat's autocorrelation method
- **Key features**: Good balance between accuracy and speed
- **Method**: `to_pitch_ac` with configurable voicing threshold

Sources: [modules/F0Predictor/PMF0Predictor.py:7-72]()

#### 2. DioF0Predictor

Uses the DIO (Distributed Inline-filter Operation) algorithm from the PyWorld library.

- **Implementation**: Combines DIO algorithm with stonemask post-processing
- **Key features**: Fast F0 extraction with reasonable accuracy
- **Notable code**: Rounds pitch values to 1 decimal place for higher stability

Sources: [modules/F0Predictor/DioF0Predictor.py:7-74]()

#### 3. HarvestF0Predictor

Implements the Harvest algorithm from the PyWorld library.

- **Implementation**: Combines Harvest algorithm with stonemask post-processing
- **Key features**: More accurate than DIO but slower computation
- **Use case**: When higher accuracy is needed for clear audio

Sources: [modules/F0Predictor/HarvestF0Predictor.py:7-69]()

### Neural Network Based

#### 4. CrepeF0Predictor

Implements CREPE (Convolutional REpresentation for Pitch Estimation), a neural network-based approach.

- **Implementation**: Wraps the CrepePitchExtractor which uses TorchCrepe
- **Key features**: 
  - High accuracy, especially for noisy signals
  - Multiple model sizes ("tiny" or "full")
  - Different decoding methods (viterbi, argmax, weighted_argmax)
- **Notable methods**: Includes median and mean filtering for smoothing outputs

Sources: [modules/F0Predictor/CrepeF0Predictor.py:7-34](), [modules/F0Predictor/crepe.py:255-340]()

#### 5. RMVPEF0Predictor

Implements RMVPE (Robust Multi-Voice Pitch Estimation), a specialized neural network for pitch extraction.

- **Implementation**: Uses a pre-trained model at "pretrain/rmvpe.pt"
- **Key features**: Particularly effective for singing voice pitch estimation
- **Post-processing**: Includes sophisticated post-processing for improved accuracy

Sources: [modules/F0Predictor/RMVPEF0Predictor.py:12-107]()

#### 6. FCPEF0Predictor

Implements FCPE (Fast CREPE), an optimized version of the CREPE model.

- **Implementation**: Uses a pre-trained model at "pretrain/fcpe.pt"
- **Key features**: 
  - Fast computation with good accuracy
  - Customizable with confidence threshold parameter
- **Architecture**: Uses PCmer (Performer-based Conformer) and specialized decoders

Sources: [modules/F0Predictor/FCPEF0Predictor.py:12-109](), [modules/F0Predictor/fcpe/model.py:20-166]()

## FCPE Model Architecture

The FCPE model is one of the more sophisticated F0 predictors in the system, with a specialized architecture:

```mermaid
flowchart TD
    Input["Mel Spectrogram Input"] --> Stack["Stack Conv Layers"]
    Stack --> Decoder["PCmer Decoder"]
    Decoder --> Norm["Layer Normalization"]
    Norm --> Dense["Dense Output Layer"]
    Dense --> Sigmoid["Sigmoid Activation"]
    Sigmoid --> CentDecoder["Cents Decoder"]
    CentDecoder --> F0Convert["Cents to F0 Conversion"]
    
    subgraph "PCmer Architecture"
        PCmerInput["Input"] --> SelfAtt["Self-Attention Layer"]
        SelfAtt --> ConformerConv["Conformer Conv Module"]
        ConformerConv --> PCmerOutput["Output"]
    end
    
    Decoder -.-> PCmerInput
    PCmerOutput -.-> Norm
```

Sources: [modules/F0Predictor/fcpe/model.py:58-166](), [modules/F0Predictor/fcpe/pcmer.py:70-372]()

## Comparison of F0 Predictors

| F0 Predictor | Technology Base | Speed | Accuracy | Memory Usage | Best For |
|--------------|-----------------|-------|----------|--------------|----------|
| PM (Parselmouth) | Signal processing | Medium | Medium | Low | General purpose, clean vocals |
| DIO | Signal processing | Fast | Medium | Low | Quick processing, limited resources |
| Harvest | Signal processing | Slow | High | Low | Accurate pitch for clean audio |
| CREPE | Neural network | Slow | Very high | High | Noisy environments, complex audio |
| RMVPE | Neural network | Medium | Very high | High | Singing voice, multi-voice audio |
| FCPE | Neural network | Fast | High | Medium | Balance of speed and accuracy |

## Using F0 Predictors in so-vits-svc

All F0 predictors share a common interface with the following key methods:

1. `compute_f0(wav, p_len=None)` - Extracts the F0 contour from an audio waveform
2. `compute_f0_uv(wav, p_len=None)` - Extracts both F0 contour and voiced/unvoiced information

The predictors are initialized with common parameters:

- `hop_length` - Frame size for F0 extraction (default: 512)
- `f0_min` - Minimum frequency to consider (default: 50Hz)
- `f0_max` - Maximum frequency to consider (default: 1100Hz)
- `sampling_rate` - Audio sampling rate (default: 44100Hz)

Neural network-based predictors have additional parameters:

- `threshold` - Confidence threshold for pitch estimation
- `device` - Computing device (GPU/CPU)
- `dtype` - Data type for computation

## F0 Processing Steps

The typical F0 extraction process includes these common steps:

1. **Raw F0 Extraction**: Using algorithm-specific methods to get initial F0 estimates
2. **Interpolation**: Filling in unvoiced or missing regions through interpolation
3. **Resizing**: Ensuring F0 length matches the target feature length
4. **Post-processing**: Additional filtering for neural network-based methods

```mermaid
sequenceDiagram
    participant Audio as "Audio Signal"
    participant F0Extractor as "F0 Predictor"
    participant Process as "Post-processing"
    
    Audio->>F0Extractor: Raw waveform
    
    alt Traditional Methods (PM, DIO, Harvest)
        F0Extractor->>F0Extractor: Extract raw F0
        F0Extractor->>Process: Raw F0 values
    else Neural Network Methods (CREPE, RMVPE, FCPE)
        F0Extractor->>F0Extractor: Process through neural network
        F0Extractor->>F0Extractor: Apply confidence threshold
        F0Extractor->>Process: Initial F0 estimates
    end
    
    Process->>Process: Interpolate missing values
    Process->>Process: Resize to target length
    Process->>Process: Return F0 contour
```

Sources: [modules/F0Predictor/PMF0Predictor.py:15-37](), [modules/F0Predictor/DioF0Predictor.py:15-37](), [modules/F0Predictor/RMVPEF0Predictor.py:54-83]()

## Integration with SVC Pipeline

F0 predictors are essential components in both the training and inference pipelines of so-vits-svc:

1. **Training phase**: Extract F0 from source audio to train the model
2. **Inference phase**: Extract F0 from input audio for pitch-aware conversion

When using F0 predictors in the inference pipeline, the extracted F0 can be optionally shifted to change the pitch of the output audio, enabling key changes while maintaining the relative pitch contour of the original performance.

For more information on how F0 is used in the overall architecture, see [Core Data Processing Pipeline](#1.2).

---

# Page: Speech Encoders

# Speech Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [vencoder/CNHubertLarge.py](vencoder/CNHubertLarge.py)
- [vencoder/ContentVec256L12_Onnx.py](vencoder/ContentVec256L12_Onnx.py)
- [vencoder/ContentVec256L9_Onnx.py](vencoder/ContentVec256L9_Onnx.py)
- [vencoder/ContentVec768L12_Onnx.py](vencoder/ContentVec768L12_Onnx.py)
- [vencoder/ContentVec768L9_Onnx.py](vencoder/ContentVec768L9_Onnx.py)
- [vencoder/HubertSoft_Onnx.py](vencoder/HubertSoft_Onnx.py)
- [vencoder/WavLMBasePlus.py](vencoder/WavLMBasePlus.py)

</details>



Speech encoders are a fundamental component of the so-vits-svc system, responsible for extracting speech features from audio data. These encoders transform raw waveforms into high-dimensional feature vectors that capture the content of speech while removing speaker-specific characteristics. This enables the voice conversion system to preserve the linguistic content and melody while changing the voice timbre.

For information about fundamental frequency (F0) prediction which complements speech encoders in the feature extraction pipeline, see [F0 Predictors](#7.2).

## Overview of Speech Encoders

```mermaid
flowchart LR
    subgraph "Speech Encoders"
        direction TB
        A["Raw Audio Waveform"] --> B["Speech Encoder"]
        B --> C["Content Features\n(Speaker-independent representations)"]
    end
    
    C --> D["SynthesizerTrn Model"]
    F["F0 (Pitch Information)"] --> D
    D --> E["Converted Voice"]
```

Speech encoders in so-vits-svc extract speaker-independent content features from audio. Instead of converting speech to text (as in traditional TTS systems), these encoders produce continuous representations that preserve the linguistic content, intonation, and timing information necessary for high-quality voice conversion.

Sources: [README.md:45-48]()

## Available Speech Encoders

The so-vits-svc framework supports several speech encoders with different architectures, characteristics, and performance profiles:

| Encoder | Hidden Dimension | Description | Pre-trained Model Required |
|---------|------------------|-------------|----------------------------|
| ContentVec (vec768l12) | 768 | 12th layer output of ContentVec, the default and recommended encoder | checkpoint_best_legacy_500.pt |
| ContentVec (vec256l9) | 256 | 9th layer output of ContentVec | checkpoint_best_legacy_500.pt |
| HubertSoft | 256 | Soft version of Hubert encoder | hubert-soft-0d54a1f4.pt |
| Whisper-PPG | Variable | Uses OpenAI's Whisper model | medium.pt |
| Whisper-PPG-large | Variable | Larger version of Whisper-PPG | large-v2.pt |
| CNHubertLarge | 1024 | Chinese Hubert Large model | chinese-hubert-large-fairseq-ckpt.pt |
| DPHubert | Variable | Distilled and Pruned Hubert | DPHuBERT-sp0.75.pth |
| WavLMBase+ | Variable | WavLM Base+ model | WavLM-Base+.pt |

ONNX versions are also available for several encoders to improve inference speed on various hardware platforms.

Sources: [README.md:127-141]()

## Architecture and Implementation

```mermaid
classDiagram
    class SpeechEncoder {
        +encoder(wav)
    }
    class ContentVec768L12 {
        +hidden_dim: 768
        +encoder(wav)
    }
    class ContentVec256L9 {
        +hidden_dim: 256
        +encoder(wav)
    }
    class HubertSoft {
        +hidden_dim: 256
        +encoder(wav)
    }
    class CNHubertLarge {
        +hidden_dim: 1024
        +encoder(wav)
    }
    class WavLMBasePlus {
        +hidden_dim: variable
        +encoder(wav)
    }
    class OnnxEncoders {
        +hidden_dim: varies
        +encoder(wav)
    }
    
    SpeechEncoder <|-- ContentVec768L12
    SpeechEncoder <|-- ContentVec256L9
    SpeechEncoder <|-- HubertSoft
    SpeechEncoder <|-- CNHubertLarge
    SpeechEncoder <|-- WavLMBasePlus
    SpeechEncoder <|-- OnnxEncoders
```

All speech encoders in so-vits-svc follow a common interface derived from the base `SpeechEncoder` class. Each encoder implements an `encoder` method that processes audio waveforms and outputs feature vectors.

### ContentVec Encoders

ContentVec encoders are based on the ContentVec model, which is designed to disentangle speaker information from content. These encoders are available in several configurations:

- **vec768l12**: Uses the 12th layer of ContentVec with 768-dimensional features (default)
- **vec256l9**: Uses the 9th layer with 256-dimensional features
- **ONNX versions**: For faster inference (vec256l9-onnx, vec256l12-onnx, vec768l9-onnx, vec768l12-onnx)

The implementation of the ONNX versions is straightforward:

```python
# Example from ContentVec768L12_Onnx
def encoder(self, wav):
    feats = wav
    if feats.dim() == 2:  # double channels
        feats = feats.mean(-1)
    assert feats.dim() == 1, feats.dim()
    feats = feats.view(1, -1)
    feats = feats.unsqueeze(0).cpu().detach().numpy()
    onnx_input = {self.model.get_inputs()[0].name: feats}
    logits = self.model.run(None, onnx_input)
    return torch.tensor(logits[0]).transpose(1, 2).to(self.dev)
```

Sources: [vencoder/ContentVec768L12_Onnx.py:24-33](), [vencoder/ContentVec256L9_Onnx.py:22-31]()

### Hubert-based Encoders

Hubert-based encoders include:

- **HubertSoft**: A soft version of Hubert with 256-dimensional features
- **CNHubertLarge**: A Chinese-specific version with 1024-dimensional features
- **DPHubert**: A distilled and pruned version for improved efficiency

The implementation of CNHubertLarge shows how these encoders work with fairseq models:

```python
# Example from CNHubertLarge
def encoder(self, wav):
    feats = wav
    if feats.dim() == 2:  # double channels
        feats = feats.mean(-1)
    assert feats.dim() == 1, feats.dim()
    feats = feats.view(1, -1)
    padding_mask = torch.BoolTensor(feats.shape).fill_(False)
    inputs = {
      "source": feats.to(wav.device),
      "padding_mask": padding_mask.to(wav.device)
    }
    with torch.no_grad():
        logits = self.model.extract_features(**inputs)
    return logits[0].transpose(1, 2)
```

Sources: [vencoder/CNHubertLarge.py:23-36](), [vencoder/HubertSoft_Onnx.py:24-33]()

### WavLM Encoder

WavLMBase+ uses the WavLM model, which is designed for speech processing tasks:

```python
# Example from WavLMBasePlus
def encoder(self, wav):
    feats = wav
    if feats.dim() == 2:  # double channels
        feats = feats.mean(-1)
    assert feats.dim() == 1, feats.dim()
    if self.cfg.normalize:
        feats = torch.nn.functional.layer_norm(feats, feats.shape)
    with torch.no_grad():
        with torch.inference_mode():
            units = self.model.extract_features(feats[None, :])[0]
            return units.transpose(1, 2)
```

Sources: [vencoder/WavLMBasePlus.py:22-32]()

### Whisper-based Encoders

Whisper-PPG and Whisper-PPG-large use OpenAI's Whisper model, which was originally designed for speech recognition. For these encoders, audio clips must be shorter than 30 seconds during both training and inference.

## Setup and Usage

```mermaid
flowchart TD
    A["Download Pre-trained Encoder"] --> B["Place in pretrain/ directory"]
    B --> C["Choose encoder in preprocessing"]
    C --> D["Run preprocess_flist_config.py with encoder flag"]
    D --> E["Run preprocess_hubert_f0.py"]
    E --> F["Train model with chosen encoder"]
    F --> G["Use same encoder for inference"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

### Setting Up Speech Encoders

1. **Download the pre-trained model** for your chosen encoder:
   - ContentVec: Download [checkpoint_best_legacy_500.pt](https://ibm.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr) or the smaller [hubert_base.pt](https://huggingface.co/lj1995/VoiceConversionWebUI/resolve/main/hubert_base.pt) (renamed to checkpoint_best_legacy_500.pt)
   - HubertSoft: Download [hubert-soft-0d54a1f4.pt](https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt)
   - Other encoders: See the README for specific download links

2. **Place the pre-trained model** in the `pretrain` directory

Sources: [README.md:86-95](), [README.md:102-105]()

### Using Speech Encoders in the Pipeline

1. **During preprocessing**, specify the encoder with the `--speech_encoder` flag:

   ```bash
   python preprocess_flist_config.py --speech_encoder vec768l12
   ```

   Available options: vec768l12, vec256l9, hubertsoft, whisper-ppg, cnhubertlarge, dphubert, whisper-ppg-large, wavlmbase+

2. **The chosen encoder** is saved in the configuration file (`config.json`) and will be used during training.

3. **For using a 4.0 model with a specific encoder**, you can modify the `config.json` to add the `speech_encoder` field:

   ```json
   "model": {
     "ssl_dim": 256,
     "n_speakers": 200,
     "speech_encoder": "vec256l9"
   }
   ```

Sources: [README.md:252-270](), [README.md:61-70]()

## Best Practices and Recommendations

### Choosing the Right Encoder

- **ContentVec (vec768l12)** is the recommended encoder for most use cases
- **vec256l9** is a lighter alternative with smaller feature dimension
- **CNHubertLarge** is recommended for Chinese speech/singing
- **Whisper-PPG** might work better for noisy audio sources

### Memory and Performance Considerations

- Higher-dimensional encoders (768/1024) require more memory but might capture more details
- ONNX versions can provide faster inference, especially on CPU
- When using Whisper-PPG, note the 30-second limitation on audio clips
- If you're experiencing high memory usage during preprocessing, try encoders with smaller hidden dimensions

### Compatibility Notes

- The speech encoder used during training must match the one used during inference
- Models trained with different encoders are not compatible with each other
- When sharing models, always document which encoder was used

Sources: [README.md:84-141](), [README.md:252-270]()

## Conclusion

Speech encoders are a critical component of the so-vits-svc voice conversion system. They extract the content information from audio while removing speaker characteristics, enabling high-quality voice conversion that preserves the original melody and pronunciation. 

The system offers a variety of encoders to choose from, with ContentVec (vec768l12) being the recommended default for most use cases. When selecting an encoder, consider factors such as the language of your dataset, memory requirements, and the specific characteristics of your audio data.

---

# Page: Vocoders

# Vocoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [vdecoder/hifigan/models.py](vdecoder/hifigan/models.py)
- [vdecoder/hifigan/utils.py](vdecoder/hifigan/utils.py)
- [vdecoder/hifiganwithsnake/models.py](vdecoder/hifiganwithsnake/models.py)
- [vdecoder/hifiganwithsnake/utils.py](vdecoder/hifiganwithsnake/utils.py)

</details>



This page documents the vocoder components used in the so-vits-svc system. Vocoders are responsible for converting spectral representations (such as mel-spectrograms) back into audio waveforms, serving as the final step in the voice conversion process. This document covers the available vocoder options, their architecture, and how they integrate with the rest of the so-vits-svc pipeline.

## What are Vocoders?

In the context of singing voice conversion, a vocoder is a component that synthesizes audio waveforms from spectral representations. The vocoders in so-vits-svc are designed specifically to generate high-quality singing voice outputs while preserving the musical characteristics of the converted audio.

```mermaid
flowchart LR
    subgraph "Singing Voice Conversion Process"
        A["Input Audio"] --> B["Feature Extraction"]
        B --> C["SVC Model"]
        C --> D["Spectral Representation"]
        D --> E["Vocoder"]
        E --> F["Converted Audio"]
    end
```

Sources: [README.md:46-49]()

## Available Vocoder Options

so-vits-svc provides two main vocoder implementations:

1. **NSF-HiFiGAN**: The default vocoder that solves sound interruption problems in regular HiFiGAN
2. **NSF-Snake-HiFiGAN**: An alternative vocoder that uses the Snake activation function for improved periodic signal modeling

These vocoders can be selected in the configuration file by setting the `vocoder_name` parameter:

```
nsf-hifigan
nsf-snake-hifigan
```

Sources: [README.md:306-310]()

## Neural Source-Filter HiFiGAN

Both vocoder options in so-vits-svc are based on the Neural Source-Filter (NSF) HiFiGAN architecture, which combines traditional source-filter theory with modern neural network approaches.

```mermaid
flowchart TD
    subgraph "NSF-HiFiGAN Architecture"
        F0["F0 Input"] --> SRC["Source Module"]
        SRC --> HARM["Harmonic Signal"]
        HARM --> MERGE["Merge Sources"]
        
        COND["Condition Input"] --> CONV_PRE["Pre Conv Layer"]
        CONV_PRE --> UPS["Upsampling Blocks"]
        
        MERGE --> NC["Noise Convs"]
        NC --> ADD["Add Operation"]
        UPS --> ADD
        
        ADD --> RES["Residual Blocks"]
        RES --> CONV_POST["Post Conv Layer"]
        CONV_POST --> OUT["Audio Output"]
    end
```

The NSF approach improves the synthesis of periodic structures in the audio, which is particularly important for singing voice conversion. By explicitly modeling the harmonic components through a source module, the vocoder can better reproduce the tonal quality of singing.

Sources: [vdecoder/hifiganwithsnake/models.py:337-411](), [vdecoder/hifigan/models.py:323-394]()

## Key Components

### Source Module

The Source Module generates harmonic content based on F0 (fundamental frequency) input:

```mermaid
flowchart LR
    subgraph "Source Module"
        F0["F0 Input"] --> SG["SineGen"]
        SG --> SW["Sine Waves"]
        SW --> LINEAR["Linear Layer"]
        LINEAR --> TANH["Tanh Activation"]
        TANH --> SM["Sine Merge"]
        
        F0 --> UV["UV Detection"]
        UV --> NOISE["Noise Generation"]
    end
```

The Source Module performs these key operations:
1. Generates sine waves at the fundamental frequency and harmonics
2. Combines these harmonics through a linear layer
3. Generates appropriate noise for voiced/unvoiced segments

Sources: [vdecoder/hifiganwithsnake/models.py:288-334](), [vdecoder/hifigan/models.py:274-320]()

### Generator Architecture

The Generator is the main component of the vocoder that combines the harmonic source signal with the conditional input:

```mermaid
flowchart TD
    subgraph "Generator"
        direction TB
        X["Mel-Spectrogram"] --> CP["Conv Pre"]
        G["Speaker Embedding"] --> COND["Conditioning Layer"]
        COND --> ADD1["Add"]
        CP --> ADD1
        
        F0["F0"] --> UP["F0 Upsampling"]
        UP --> SRC["Source Module"]
        SRC --> HS["Harmonic Source"]
        
        ADD1 --> UR["Upsample Blocks"]
        UR --> ADD2["Add"]
        HS --> NC["Noise Convs"]
        NC --> ADD2
        
        ADD2 --> RB["ResBlocks"]
        RB --> CP2["Conv Post"]
        CP2 --> TANH["Tanh"]
        TANH --> Y["Output Audio"]
    end
```

The Generator includes:
1. An initial convolutional layer for processing the input features
2. Upsampling layers to increase temporal resolution
3. Residual blocks for capturing complex patterns
4. A harmonic source component that's mixed with the processed features
5. A final convolutional layer to produce the waveform

Sources: [vdecoder/hifiganwithsnake/models.py:337-414](), [vdecoder/hifigan/models.py:323-394]()

### Snake vs. Leaky ReLU Activation

The key difference between the standard NSF-HiFiGAN and NSF-Snake-HiFiGAN is the activation function used:

1. **NSF-HiFiGAN** uses Leaky ReLU activation functions
2. **NSF-Snake-HiFiGAN** uses Snake activation functions

The Snake activation function is better at modeling periodic signals, which is particularly important for singing voice synthesis. It approximates sinusoidal functions, helping the model generate smoother and more natural-sounding audio for musical content.

Sources: [vdecoder/hifiganwithsnake/models.py:367](), [vdecoder/hifigan/models.py:377]()

## Technical Implementation

### ResBlock Implementation

The vocoder uses residual blocks to process the audio features. There are two variants:

```mermaid
flowchart TB
    subgraph "ResBlock1"
        X1["Input"] --> A1["Activation"]
        A1 --> C1["Conv1D"]
        C1 --> A2["Activation"]
        A2 --> C2["Conv1D"]
        C2 --> ADD1["Add"]
        X1 --> ADD1
        ADD1 --> Y1["Output"]
    end

    subgraph "ResBlock2"
        X2["Input"] --> A3["Activation"]
        A3 --> C3["Conv1D"]
        C3 --> ADD2["Add"]
        X2 --> ADD2
        ADD2 --> Y2["Output"]
    end
```

ResBlock1 has two convolutional layers with activations, while ResBlock2 is a simpler version with only one convolutional layer. The choice of which ResBlock to use is determined by the configuration parameter `resblock`.

Sources: [vdecoder/hifiganwithsnake/models.py:38-111](), [vdecoder/hifigan/models.py:36-97]()

### Upsampling Architecture

The upsampling process expands the temporal resolution of the features to match the audio sample rate:

```mermaid
flowchart LR
    subgraph "Upsampling Architecture"
        X["Input Features"] --> CP["Conv Pre"]
        CP --> UP1["Upsample 1"]
        UP1 --> UP2["Upsample 2"]
        UP2 --> UP3["Upsample 3"]
        UP3 --> UP4["Upsample 4"]
        UP4 --> POST["Conv Post"]
        POST --> Y["Output Waveform"]
        
        F0["F0 Input"] --> FS["F0 Upsampling"]
        FS --> SM["Source Module"]
        SM --> NC1["Noise Conv 1"]
        SM --> NC2["Noise Conv 2"]
        SM --> NC3["Noise Conv 3"]
        SM --> NC4["Noise Conv 4"]
        
        NC1 --> ADD1["Add"]
        UP1 --> ADD1
        
        NC2 --> ADD2["Add"]
        UP2 --> ADD2
        
        NC3 --> ADD3["Add"]
        UP3 --> ADD3
        
        NC4 --> ADD4["Add"]
        UP4 --> ADD4
    end
```

Each upsampling layer increases the temporal resolution, and the harmonic source is progressively injected at each stage to ensure that the harmonic structure is maintained throughout the generation process.

Sources: [vdecoder/hifiganwithsnake/models.py:352-401](), [vdecoder/hifigan/models.py:338-389]()

## Integration with so-vits-svc

### Configuration

The vocoder is specified in the `config.json` file through the `vocoder_name` parameter:

```json
{
  "vocoder_name": "nsf-hifigan"
}
```

Available options are:
- `nsf-hifigan`: Default Neural Source-Filter HiFiGAN
- `nsf-snake-hifigan`: Enhanced version with Snake activation function

Sources: [README.md:286-291]()

### Pretrained Models

For optimal performance, so-vits-svc provides pretrained vocoder models that can be downloaded and used:

```
pretrain/nsf_hifigan/config.json
pretrain/nsf_hifigan/model.pt
pretrain/nsf_hifigan/DUMMY
pretrain/nsf_hifigan/g_00000000
```

These models can be downloaded from the project's release page or via the command:

```shell
wget -P pretrain/ https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip
unzip -od pretrain/nsf_hifigan pretrain/nsf_hifigan_20221211.zip
```

Sources: [README.md:159-171]()

## Enhancement Usage

The NSF-HiFiGAN vocoder can also be used as an optional enhancer to improve audio quality in certain cases:

```mermaid
flowchart LR
    subgraph "Enhancement Flow"
        SVC["SVC Output"] --> EH{{"Use Enhancer?"}}
        EH -- Yes --> VOC["NSF-HiFiGAN Enhancer"]
        VOC --> OUT1["Enhanced Output"]
        EH -- No --> OUT2["Direct Output"]
    end
```

When using the vocoder as an enhancer, it can help improve the quality of converted audio, particularly for models trained on limited datasets. However, for well-trained models, it may have a negative effect on audio quality.

The enhancer can be enabled during inference using the `-eh` or `--enhance` flag:

```shell
python inference_main.py -m "model.pth" -c "config.json" -n "input.wav" -eh
```

Sources: [README.md:389-390]()

## Technical Notes

1. When shallow diffusion is enabled, the NSF-HiFiGAN enhancer is automatically disabled to avoid conflicting enhancements.
2. The vocoder configuration includes parameters for sampling rate, upsample rates, and resblock configurations.
3. The NSF-HiFiGAN approach helps solve audio interruption issues that were present in the original VITS implementation.

## Summary

The vocoders in so-vits-svc play a crucial role in generating high-quality converted singing voices. The NSF-HiFiGAN and NSF-Snake-HiFiGAN implementations incorporate harmonic signal modeling to better capture the periodic nature of singing voices, resulting in improved audio quality and reduced interruptions in the output audio.

By selecting the appropriate vocoder and configuration, users can optimize the quality of their voice conversion results based on their specific use case and training data characteristics.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This page provides a comprehensive guide for deploying so-vits-svc models in production environments. It covers model compression techniques, ONNX export procedures, and various deployment options for inference. For information about performing inference during development and testing, see [Inference](#5).

## 1. Deployment Overview

So-vits-svc models can be deployed in various ways, from simple command-line inference to integration with specialized voice conversion applications. The deployment process typically involves:

1. Compressing the trained model (optional)
2. Exporting to ONNX format (for production deployments)
3. Setting up the deployment environment
4. Configuring the inference parameters

```mermaid
flowchart TD
    subgraph "Model Preparation"
        Trained["Trained Model (.pth)"] --> Compress["Model Compression"]
        Compress --> Export["ONNX Export"]
    end
    
    subgraph "Deployment Options"
        Export --> CLI["Command Line Inference"]
        Export --> WebUI["Web Interface"]
        Export --> Specialized["Specialized Applications"]
        Export --> RealTime["Real-time Voice Conversion"]
    end
    
    subgraph "Performance Options"
        PerformanceOpt["Performance Optimization"] --> CLI
        PerformanceOpt --> WebUI
        PerformanceOpt --> Specialized
        PerformanceOpt --> RealTime
    end
```

Sources: [README.md:490-502](), [README.md:445-457]()

## 2. Model Compression

Before deployment, you can compress the model to reduce its size without affecting inference quality. The compressed model is approximately 1/3 the size of the original as it removes components needed only for further training.

### 2.1 Compression Process

Use the `compress_model.py` script with the following parameters:

```
python compress_model.py -c="configs/config.json" -i="logs/44k/G_30400.pth" -o="logs/44k/release.pth"
```

Where:
- `-c`: Path to the configuration file
- `-i`: Input model path
- `-o`: Output compressed model path

The compression process removes optimizer states, EMA parameters, and other training-specific data, resulting in a significantly smaller file size while retaining full inference capabilities.

Sources: [README.md:445-457]()

## 3. ONNX Export

Converting your model to ONNX format allows for deployment across a wider range of platforms and enables integration with optimized inference runtimes.

### 3.1 Export Procedure

```mermaid
flowchart LR
    subgraph "Export Process"
        direction LR
        PrepareFolder["Create Project Folder"] --> PrepareFiles["Place Model Files"]
        PrepareFiles --> ModifyScript["Modify Export Script"]
        ModifyScript --> RunExport["Run Export Script"]
        RunExport --> ONNXModel["model.onnx"]
    end
```

1. Create a folder named `checkpoints` in the root directory
2. Inside the `checkpoints` folder, create a subfolder for your project (e.g., `my_project`)
3. Rename your trained model to `model.pth` and your configuration file to `config.json`
4. Place these files in your project subfolder
5. Modify the export script:
   - Open `onnx_export.py`
   - Change the line `path = "NyaruTaffy"` to your project folder name (e.g., `path = "my_project"`)
6. Run the export script:
   ```
   python onnx_export.py
   ```
7. After execution, a `model.onnx` file will be generated in your project folder

For speaker mixing functionality, use the `onnx_export_speaker_mix.py` script instead, which follows the same general process.

### 3.2 ONNX Export Limitations

Note that some components, particularly the Hubert speech encoder, have compatibility issues with ONNX:

- Hubert ONNX models should be obtained from MoeSS rather than converted directly
- This is due to unsupported operators and constant-related issues in the fairseq implementation
- If you need to use these components, you'll need to use pre-exported versions

Sources: [README.md:490-502]()

## 4. Deployment Options

So-vits-svc offers multiple deployment options, each with different trade-offs in terms of ease of use, functionality, and performance.

### 4.1 Deployment Comparison

| Deployment Method | Ease of Setup | Real-time Capability | UI | Special Features | Use Case |
|-------------------|---------------|----------------------|----|------------------|----------|
| Command Line | Simple | Limited | No | Full control over parameters | Batch processing, scripting |
| Web UI | Moderate | Yes | Yes | Interactive interface, speaker mixing | Development, demonstration |
| Google Colab | Simple | Limited | Yes | No local setup required | Testing, occasional use |
| MoeVoiceStudio | Complex | Yes | Yes | F0 editor, timeline editor | Production, advanced editing |
| Voice Changer | Moderate | Yes | Yes | Real-time conversion | Live streaming, performance |

### 4.2 Command Line Deployment

The simplest deployment method uses the inference script directly:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "speaker_name" -cl 0
```

Key parameters:
- `-m` / `--model_path`: Path to the model
- `-c` / `--config_path`: Path to the configuration file
- `-n` / `--clean_names`: Input WAV filename (located in the `raw` folder)
- `-t` / `--trans`: Pitch shift in semitones
- `-s` / `--spk_list`: Target speaker name
- `-cl` / `--clip`: Audio clip duration in seconds (0 for automatic)

Additional optional parameters:
- `-f0p` / `--f0_predictor`: F0 prediction method (`crepe`, `pm`, `dio`, `harvest`, `rmvpe`, `fcpe`)
- `-a` / `--auto_predict_f0`: Enable automatic pitch prediction
- `-eh` / `--enhance`: Enable NSF_HIFIGAN enhancer
- `-shd` / `--shallow_diffusion`: Enable shallow diffusion
- `-cr` / `--cluster_infer_ratio`: Clustering ratio (0-1)
- `-fr` / `--feature_retrieval`: Enable feature retrieval

Sources: [README.md:365-401]()

### 4.3 Web UI Deployment

The project includes a web-based interface (`webUI.py`) that provides a more user-friendly deployment option:

```
python webUI.py
```

The Web UI offers:
- Interactive file upload
- Speaker selection
- Real-time parameter adjustment
- Voice conversion preview
- Speaker mixing capabilities

Sources: [README.md:463-467]()

### 4.4 Specialized Applications

Several external applications support so-vits-svc models for more specialized deployment scenarios:

#### 4.4.1 MoeVoiceStudio

[MoeVoiceStudio](https://github.com/NaruseMioShirakana/MoeVoiceStudio) is a specialized application that uses ONNX models and provides:

- Visual F0 editor for precise pitch control
- Speaker mix timeline editor
- Enhanced audio processing capabilities

#### 4.4.2 Voice Changer

[Voice Changer](https://github.com/w-okada/voice-changer) supports real-time voice conversion with so-vits-svc models and is ideal for:

- Live streaming applications
- Real-time performance
- Low-latency voice conversion

Sources: [README.md:15-20]()

## 5. Real-time Deployment Considerations

Real-time voice conversion requires special considerations for latency and performance.

```mermaid
flowchart LR
    subgraph "Real-time Processing Pipeline"
        direction LR
        Audio["Audio Input"] --> Preprocess["Preprocessing"]
        Preprocess --> F0["F0 Extraction"]
        F0 --> Features["Feature Extraction"]
        Features --> Model["SVC Model Inference"]
        Model --> Vocoder["Vocoder"]
        Vocoder --> Output["Converted Output"]
    end
    
    subgraph "Optimization Points"
        OptF0["Faster F0 Predictor"] -.-> F0
        OptEnc["Optimized Encoder"] -.-> Features
        OptONNX["ONNX Runtime"] -.-> Model
        OptInf["Batch Size Tuning"] -.-> Model
    end
```

### 5.1 Optimizing for Real-time

1. **F0 Predictor Selection**:
   - For real-time applications, `dio` or `harvest` are faster than `crepe`
   - FCPE (Fast Context-based Pitch Estimator) is specifically designed for real-time applications

2. **Model Optimization**:
   - Use ONNX export for optimized inference
   - Consider using smaller models when possible
   - On Windows, DirectML acceleration can improve performance
   - On Linux, CUDA or TensorRT acceleration is recommended

3. **Hardware Requirements**:
   - Real-time conversion works best on systems with:
     - Modern CPU (Intel Core i5/i7 or AMD Ryzen 5/7 or better)
     - NVIDIA GPU with at least 4GB VRAM
     - At least 8GB system RAM

4. **Audio Settings**:
   - Lower buffer sizes reduce latency but increase CPU load
   - 44.1kHz sample rate is required for most models
   - Consider downsampling for inference and upsampling output if performance is an issue

Sources: [README.md:183-191](), [README.md:15-20]()

## 6. Advanced Deployment Features

### 6.1 Model Quantization

When deploying with ONNX, you can further reduce model size and improve inference speed through quantization:

- FP16 quantization: Reduces precision but maintains good quality
- INT8 quantization: More aggressive compression with some quality reduction

This requires using the ONNX Runtime's quantization tools after export.

### 6.2 Batch Processing

For processing multiple files, create a batch script that calls the inference script for each file:

```python
import os
import subprocess

input_dir = "raw"
output_dir = "results"
model_path = "logs/44k/G_30400.pth"
config_path = "configs/config.json"
speaker = "target_speaker"

for filename in os.listdir(input_dir):
    if filename.endswith(".wav"):
        subprocess.run([
            "python", "inference_main.py",
            "-m", model_path,
            "-c", config_path,
            "-n", filename,
            "-t", "0",
            "-s", speaker,
            "-cl", "0"
        ])
```

### 6.3 Server Deployment

For multi-user scenarios, you can deploy the model as a service:

```mermaid
flowchart TB
    subgraph "Server Deployment"
        APIServer["REST API Server"] --> ModelService["Model Service"]
        ModelService --> ModelInstance1["Model Instance 1"]
        ModelService --> ModelInstance2["Model Instance 2"]
        ModelService --> ModelInstanceN["Model Instance N"]
    end
    
    Client1["Client 1"] --> APIServer
    Client2["Client 2"] --> APIServer
    ClientN["Client N"] --> APIServer
```

This approach is suitable for:
- Web applications serving multiple users
- Centralized processing of conversion requests
- Serving multiple models from a single endpoint

## 7. Troubleshooting Deployment Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| CUDA out of memory | Model too large for GPU | Reduce batch size, use model compression |
| Slow inference | Inefficient F0 predictor | Switch to faster F0 predictor like dio or fcpe |
| Audio quality issues | Enhancement features disabled | Enable NSF_HIFIGAN enhancer or shallow diffusion |
| ONNX model fails | Unsupported operations | Use pre-exported models from MoeSS |
| Stuttering in real-time | Buffer size too small | Increase buffer size in audio settings |
| Electrical noise artifacts | Processing artifacts | Enable shallow diffusion to reduce artifacts |

Sources: [README.md:386-401]()

## 8. Summary

So-vits-svc offers flexible deployment options suitable for various use cases, from simple command-line inference to specialized real-time applications. By compressing models and exporting to ONNX format, you can optimize for production environments while maintaining conversion quality.

For most production use cases, the recommended approach is:
1. Compress the model using `compress_model.py`
2. Export to ONNX format for cross-platform compatibility
3. Choose the appropriate deployment method based on your specific requirements
4. Fine-tune performance parameters for your hardware and use case

With the right configuration, so-vits-svc models can provide high-quality voice conversion in both batch processing and real-time applications.

---

# Page: ONNX Export

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx_export.py](onnx_export.py)
- [onnx_export_old.py](onnx_export_old.py)
- [onnxexport/model_onnx_speaker_mix.py](onnxexport/model_onnx_speaker_mix.py)

</details>



This document explains how to export so-vits-svc models to ONNX format for deployment and inference in environments without PyTorch dependencies. ONNX (Open Neural Network Exchange) is a standardized format that allows machine learning models to be used across different frameworks and platforms.

## Purpose and Overview

The ONNX export functionality in so-vits-svc converts trained voice conversion models to a standardized format for:
- Deployment in environments without PyTorch
- Faster inference through optimized runtimes 
- Integration with various applications and platforms
- Supporting real-time voice conversion applications

```mermaid
flowchart TD
    A["Trained PyTorch Model"] --> B["OnnxExport Function"]
    B --> C["ONNX Model"]
    C --> D["MoeVS Configuration"]
    D --> E["Deployment Environments"]
```

Sources: [onnx_export.py:11-144]()

## Export Process

The export process is handled by the `OnnxExport` function in `onnx_export.py`. Here's how it works:

```mermaid
flowchart LR
    subgraph "OnnxExport Function"
        A["Load Config"] --> B["Instantiate SynthesizerTrn"]
        B --> C["Load Model Weights"]
        C --> D["Create Test Inputs"]
        D --> E1["Setup Export Parameters"]
        E1 --> F["torch.onnx.export()"]
        F --> G["Generate MoeVS Config"]
    end
    
    H["checkpoints/{model_name}/config.json"] --> A
    I["checkpoints/{model_name}/model.pth"] --> C
    F --> J["checkpoints/{model_name}/{model_name}_SoVits.onnx"]
    G --> K["checkpoints/{model_name}.json"]
```

Sources: [onnx_export.py:11-137]()

### Key Steps:

1. **Load model configuration**:
   ```python
   hps = utils.get_hparams_from_file(f"checkpoints/{path}/config.json")
   ```

2. **Initialize model**:
   ```python
   SVCVITS = SynthesizerTrn(
       hps.data.filter_length // 2 + 1,
       hps.train.segment_size // hps.data.hop_length,
       **hps.model)
   ```

3. **Load weights**:
   ```python
   _ = utils.load_checkpoint(f"checkpoints/{path}/model.pth", SVCVITS, None)
   ```

4. **Create test inputs** (for model tracing):
   ```python
   test_hidden_unit = torch.rand(1, num_frames, SVCVITS.gin_channels)
   test_pitch = torch.rand(1, num_frames)
   # Additional test tensors...
   ```

5. **Export model**:
   ```python
   torch.onnx.export(
       SVCVITS,
       test_inputs,
       f"checkpoints/{path}/{path}_SoVits.onnx",
       dynamic_axes=daxes,
       do_constant_folding=False,
       opset_version=16,
       # Additional parameters...
   )
   ```

6. **Generate MoeVS configuration**:
   ```python
   MoeVSConf = {
       "Folder": f"{path}",
       "Name": f"{path}",
       "Type": "SoVits",
       # Additional configuration...
   }
   ```

Sources: [onnx_export.py:11-137]()

## Model Architecture for ONNX Export

The ONNX export uses a slightly modified version of the SynthesizerTrn model optimized for export. The model is defined in `onnxexport/model_onnx_speaker_mix.py`.

```mermaid
classDiagram
    class SynthesizerTrn {
        +pre: nn.Conv1d
        +enc_p: TextEncoder
        +enc_q: Encoder
        +flow: ResidualCouplingBlock/TransformerCouplingBlock
        +dec: Generator
        +f0_decoder: F0Decoder
        +emb_g: nn.Embedding
        +emb_uv: nn.Embedding
        +forward(c, f0, mel2ph, uv, noise, g, vol)
        +export_chara_mix(speakers_mix)
    }
    
    SynthesizerTrn --> TextEncoder
    SynthesizerTrn --> Encoder
    SynthesizerTrn --> "ResidualCouplingBlock/TransformerCouplingBlock"
    SynthesizerTrn --> Generator
    SynthesizerTrn --> F0Decoder
    
    class TextEncoder {
        +out_channels
        +hidden_channels
        +f0_emb: nn.Embedding
        +enc_: attentions.Encoder
        +proj: nn.Conv1d
        +forward(x, x_mask, f0, z)
    }
    
    class F0Decoder {
        +prenet: nn.Conv1d
        +decoder: attentions.FFT
        +proj: nn.Conv1d
        +f0_prenet: nn.Conv1d
        +cond: nn.Conv1d
        +forward(x, norm_f0, x_mask, spk_emb)
    }
```

Sources: [onnxexport/model_onnx_speaker_mix.py:92-365]()

## Input and Output Tensors

The ONNX model requires specific input tensors and produces an output audio tensor:

### Input Tensors

| Name | Description | Shape | Dynamic Axes |
|------|-------------|-------|-------------|
| `c` | Content vector from speech encoder | [batch_size, num_frames, hidden_size] | [0, 1] |
| `f0` | Fundamental frequency | [batch_size, num_frames] | [1] |
| `mel2ph` | Mel-to-phone mapping | [batch_size, num_frames] | [1] |
| `uv` | Voiced/unvoiced flags | [batch_size, num_frames] | [1] |
| `noise` | Noise tensor | [batch_size, 192, num_frames] | [2] |
| `sid` | Speaker ID or mixing weights | Varies based on config | [0] (if speaker mixing) |
| `vol` | Volume (optional) | [batch_size, num_frames] | [1] |

### Output Tensor

| Name | Description | Shape |
|------|-------------|-------|
| `audio` | Generated audio waveform | [batch_size, audio_length] |

Sources: [onnx_export.py:49-72]()

## Speaker Mixing Support

A key feature of the ONNX export is support for speaker mixing, which allows blending the voice characteristics of multiple speakers.

```mermaid
flowchart TD
    subgraph "SynthesizerTrn.export_chara_mix()"
        A["Create speaker_map tensor"] --> B["Loop through speakers"]
        B --> C["Extract embeddings for each speaker"]
        C --> D["Set export_mix flag"]
    end
    
    subgraph "Forward Function with Mixing"
        E["Check if export_mix is active"] --> F["Reshape speaker weights"]
        F --> G["Multiply with speaker_map"]
        G --> H["Sum across speaker dimension"]
        H --> I["Pass to model components"]
    end
    
    D --> E
```

Sources: [onnxexport/model_onnx_speaker_mix.py:324-344]()

### Speaker Mixing Process:

1. **Setting up speaker mixing**:
   ```python
   SVCVITS.export_chara_mix(hps.spk)
   ```

2. **Creating weight tensor**:
   ```python
   spk_mix = []
   for i in range(n_spk):
       spk_mix.append(1.0/float(n_spk))
   test_sid = torch.tensor(spk_mix)
   ```

3. **In the model's forward pass**:
   ```python
   if self.export_mix:
       g = g.reshape((g.shape[0], g.shape[1], 1, 1, 1))
       g = g * self.speaker_map
       g = torch.sum(g, dim=1)
       g = g.transpose(0, -1).transpose(0, -2).squeeze(0)
   ```

Sources: [onnx_export.py:36-44](), [onnxexport/model_onnx_speaker_mix.py:339-344]()

## Dynamic Axes Configuration

To support variable input lengths, the ONNX export uses dynamic axes:

```python
daxes = {
    "c": [0, 1],         # Batch size and sequence length
    "f0": [1],           # Sequence length
    "mel2ph": [1],       # Sequence length
    "uv": [1],           # Sequence length
    "noise": [2],        # Sequence length
    "sid": [0]           # Batch size (for speaker mixing)
}
```

This allows the exported model to process inputs of varying lengths during inference, which is essential for real-time applications.

Sources: [onnx_export.py:49-64]()

## MoeVS Configuration

The export process generates a configuration file for MoeVS, which contains metadata about the model:

```json
{
    "Folder": "model_name",
    "Name": "model_name",
    "Type": "SoVits",
    "Rate": 44100,
    "Hop": 512,
    "Hubert": "vec-768-layer-12",
    "SoVits4": true,
    "SoVits3": false,
    "CharaMix": true,
    "Volume": true,
    "HiddenSize": 768,
    "Characters": ["speaker1", "speaker2"]
}
```

This configuration helps deployment tools understand how to use the model correctly.

Sources: [onnx_export.py:120-137]()

## Usage

### Command Line Export

To export a model to ONNX format:

```bash
python onnx_export.py --model_name MODEL_NAME
```

Where `MODEL_NAME` is the name of the model folder in the `checkpoints` directory.

Sources: [onnx_export.py:140-144]()

### Output Files

After exporting, you'll have:
1. `checkpoints/MODEL_NAME/MODEL_NAME_SoVits.onnx` - The ONNX model file
2. `checkpoints/MODEL_NAME.json` - The MoeVS configuration file

These files can be used with ONNX Runtime or other ONNX-compatible inference frameworks.

Sources: [onnx_export.py:106-137]()

## Technical Considerations

1. **ONNX Version**: The export uses ONNX opset version 16, which may not be compatible with all ONNX runtimes.

2. **Test Inputs**: The export uses random test inputs with 200 frames, which is sufficient for tracing the model's computation graph.

3. **Volume Embedding**: If the model was trained with volume embedding, this feature is preserved in the ONNX export and the input will require an additional volume tensor.

4. **Vocoder Export**: The export process calls `SVCVITS.dec.OnnxExport()` before exporting the full model to prepare the vocoder for export.

Sources: [onnx_export.py:69-101]()

## Limitations

1. The ONNX export is optimized for inference and does not support training.

2. Some features, like shallow diffusion or advanced post-processing, may not be included in the ONNX export.

3. For speaker mixing, the mixing weights must be determined at inference time.

4. The export process uses CPU for conversion, which can be slow for large models.

Sources: [onnx_export.py:12-22]()

---

# Page: Model Compression

# Model Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [edgetts/tts.py](edgetts/tts.py)
- [edgetts/tts_voices.py](edgetts/tts_voices.py)
- [webUI.py](webUI.py)

</details>



## Overview

This page documents the model compression feature in the So-VITS-SVC system. The model compression process removes training-specific data from trained models to reduce their size while preserving all inference capabilities. For information about exporting models to different formats like ONNX, see [ONNX Export](#8.1).

## Purpose of Model Compression

The trained models in So-VITS-SVC contain data necessary for continued training, including optimizer states, learning rate schedulers, and other training metadata. This information is essential if you want to resume training but is not needed for inference. Model compression removes this training-specific data, resulting in:

- Reduced file size (approximately 1/3 of the original size)
- Smaller storage requirements for model distribution
- Potentially faster loading times during inference
- Simplified deployment without unnecessary data

```mermaid
graph TD
    subgraph "Model Compression Process"
        A["Full Model (.pth)"] --> |"Remove optimizer states\nand training data"| B["Compressed Model (.pth)"]
        
        classDef models fill:#f9f9f9,stroke:#333,stroke-width:1px;
        class A,B models;
    end
```

Sources: [README.md:446-452](), [README_zh_CN.md:448-457](), [webUI.py:394-404]()

## Comparison of Full vs. Compressed Models

| Feature | Full Model | Compressed Model |
|---------|------------|------------------|
| File Size | ~600MB | ~200MB |
| Contains Optimizer States | Yes | No |
| Contains Training Metadata | Yes | No |
| Inference Capability | Full | Full |
| Can Resume Training | Yes | **No** |
| Suitable for Deployment | Less ideal | Ideal |

Sources: [webUI.py:396-398]()

## When to Use Model Compression

Model compression should be used only after you have:

1. Completed all training iterations
2. Validated the model's performance
3. Determined that no further fine-tuning is needed

**Warning**: This is a one-way operation. Once a model is compressed, it cannot be used for further training.

```mermaid
flowchart TD
    A["Train Model"] --> B["Evaluate Model"]
    B --> C{"Satisfied with\nperformance?"}
    C -->|"No"| A
    C -->|"Yes"| D["Compress Model"]
    D --> E["Deploy for Inference"]
    
    style C stroke-width:2px
```

Sources: [webUI.py:396-398]()

## How to Compress a Model

### Using the Web UI

The So-VITS-SVC WebUI provides a simple interface for model compression under the "小工具/实验室特性" (Small Tools/Lab Features) tab.

1. Navigate to the "模型压缩工具" (Model Compression Tool) section
2. Upload your trained model file (.pth)
3. Click the "压缩模型" (Compress Model) button
4. The compressed model will be saved with "_compressed" appended to the original filename

```mermaid
graph LR
    A["Select Model"] --> B["Upload Model"]
    B --> C["Click 'Compress Model' Button"]
    C --> D["Download Compressed Model"]
    
    classDef steps fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D steps;
```

Sources: [webUI.py:394-404](), [webUI.py:244-253]()

### Using Command Line

For more control or batch processing, you can use the command-line interface:

```
python compress_model.py -c="configs/config.json" -i="logs/44k/G_30400.pth" -o="logs/44k/release.pth"
```

Parameters:
- `-c` : Path to the configuration file
- `-i` : Path to the input model file
- `-o` : Path to save the compressed model

Sources: [README.md:450-452](), [README_zh_CN.md:454-456]()

## Technical Implementation

The model compression is implemented in `compress_model.py` through the `removeOptimizer` function. This function:

1. Loads the PyTorch model from the specified path
2. Removes optimizer states and other training-specific data
3. Saves only the essential model parameters needed for inference
4. Writes the compressed model to the specified output path

```mermaid
graph TD
    subgraph "removeOptimizer Function"
        A["Load Model"] --> B["Extract Model Weights"]
        B --> C["Remove Optimizer States"]
        C --> D["Remove Training Metadata"]
        D --> E["Save Compressed Model"]
    end
    
    classDef funcSteps fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E funcSteps;
```

Sources: [webUI.py:244-253]()

## System Architecture Context

Model compression sits between the training and deployment phases in the So-VITS-SVC workflow:

```mermaid
graph LR
    subgraph "So-VITS-SVC Workflow"
        A["Data Processing"] --> B["Model Training"]
        B --> C["Model Evaluation"]
        C --> D["Model Compression"]
        D --> E["Model Deployment"]
        
        subgraph "Deployment Options"
            E --> F["Command Line Inference"]
            E --> G["Web UI"]
            E --> H["ONNX Export"]
        end
    end
    
    classDef phases fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H phases;
```

Sources: [README.md:470-498]()

## Best Practices

1. **Create Backups**: Always keep a copy of the original uncompressed model in case you need to resume training later
2. **Version Control**: Use a clear naming convention that indicates the model is compressed
3. **Validation**: Verify that the compressed model produces the same outputs as the original model before distribution
4. **Documentation**: Document which models have been compressed to avoid confusion

## Limitations

- **Irreversible Process**: Once compressed, models cannot be used for further training
- **Config File Dependency**: The compressed model still requires the original configuration file for inference

Sources: [webUI.py:396-398]()

## Conclusion

Model compression is a valuable tool for reducing storage requirements and simplifying model distribution in the So-VITS-SVC system. By removing training-specific data, models can be significantly reduced in size without compromising inference capabilities. This feature is particularly useful for final model deployment and distribution.

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This document provides solutions to common issues that users encounter when working with so-vits-svc, along with answers to frequently asked questions. For specific information about installation procedures, see [Installation](#2), data preparation guidelines, see [Data Preparation](#3), or for inference usage, see [Inference](#5).

## Common Installation Issues

### Environment Setup Problems

```mermaid
flowchart TD
    Start["Installation Start"] --> PythonCheck["Check Python Version"]
    PythonCheck --> |"Not 3.8.9"| PythonIssue["Python Version Issue"]
    PythonIssue --> PythonInstall["Install Python 3.8.9"]
    PythonCheck --> |"3.8.9"| Dependencies["Install Dependencies"]
    Dependencies --> |"Error"| DependencyIssue["Dependency Issue"]
    DependencyIssue --> CheckGPU["Check GPU/CUDA Compatibility"]
    CheckGPU --> |"Incompatible"| FixCUDA["Install Correct CUDA Version"]
    CheckGPU --> |"Compatible"| TryRequirements["Try manual pip install"]
    Dependencies --> |"Success"| PretrainedModels["Download Pretrained Models"]
    PretrainedModels --> |"Error"| ModelDownloadIssue["Model Download Issue"]
    ModelDownloadIssue --> ManualDownload["Manual Download and Placement"]
    PretrainedModels --> |"Success"| Complete["Installation Complete"]
    TryRequirements --> Dependencies
    ManualDownload --> PretrainedModels
    PythonInstall --> PythonCheck
    FixCUDA --> Dependencies
```

Sources: [README.md:75-76](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:80-141](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### CUDA Out of Memory Errors

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA out of memory during preprocessing | Audio files too large | Slice audio files to 5-15s segments |
| CUDA out of memory during training | Batch size too large | Reduce batch size in config.json |
| CUDA out of memory during inference | Audio too long | Use `--clip` parameter to force shorter segments |

Sources: [README.md:219-232](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:284-300](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Missing Pretrained Models

If you encounter errors related to missing pretrained models, ensure you've downloaded all required models based on your configuration:

```mermaid
flowchart TD
    Start["Error: Missing Model"] --> CheckEncoder["Check Speech Encoder Type"]
    
    CheckEncoder --> |"ContentVec"| DownloadContentVec["Download ContentVec"]
    DownloadContentVec --> PlaceContentVec["Place in pretrain/"]

    CheckEncoder --> |"HubertSoft"| DownloadHubert["Download HubertSoft"]
    DownloadHubert --> PlaceHubert["Place in pretrain/"]

    CheckEncoder --> |"Whisper-PPG"| DownloadWhisper["Download Whisper model"]
    DownloadWhisper --> PlaceWhisper["Place in pretrain/"]

    CheckEncoder --> |"CNHubert/DPHubert"| DownloadCN["Download CN/DP Hubert"]
    DownloadCN --> PlaceCN["Place in pretrain/"]

    CheckEncoder --> |"WavLM"| DownloadWavLM["Download WavLM"]
    DownloadWavLM --> PlaceWavLM["Place in pretrain/"]

    CheckF0Predictor["Check F0 Predictor"] --> |"RMVPE"| DownloadRMVPE["Download RMVPE model"]
    DownloadRMVPE --> PlaceRMVPE["Place in pretrain/"]

    CheckF0Predictor --> |"FCPE"| DownloadFCPE["Download FCPE model"]
    DownloadFCPE --> PlaceFCPE["Place in pretrain/"]

    CheckNSF["Using NSF-HIFIGAN?"] --> |"Yes"| DownloadNSF["Download NSF-HIFIGAN"]
    DownloadNSF --> PlaceNSF["Place in pretrain/nsf_hifigan/"]

    PlaceContentVec & PlaceHubert & PlaceWhisper & PlaceCN & PlaceWavLM & PlaceRMVPE & PlaceFCPE & PlaceNSF --> Complete["Retry Operation"]
```

Sources: [README.md:80-194](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Data Preparation Issues

### Dataset Structure Problems

If your data preparation fails, check that your dataset follows the required structure:

```
dataset_raw
├───speaker0
│   ├───audio1.wav
│   ├───...
│   └───audioN.wav
└───speaker1
    ├───audio1.wav
    ├───...
    └───audioN.wav
```

All files must be in WAV format. Speaker folder names can be customized.

Sources: [README.md:195-221](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Audio Processing Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Poor quality results | Audio files too long/short | Slice to 5-15s segments |
| Silent spots in output | Pauses in training data | Remove long silences from training data |
| Out of memory during processing | Trying to process all files at once | Increase `--num_processes` parameter |
| Audio quality degradation | Loudness normalization issues | Use `--skip_loudnorm` and process with professional audio software |

Sources: [README.md:219-232](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:237-249](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Training Issues

### Training Process Diagram

```mermaid
flowchart TD
    Start["Training Start"] --> ConfigCheck["Check config.json parameters"]
    ConfigCheck --> |"Incorrect"| FixConfig["Adjust batch_size, keep_ckpts, etc."]
    FixConfig --> ConfigCheck
    
    ConfigCheck --> |"Correct"| TrainingStart["Start Training"]
    TrainingStart --> |"CUDA OOM"| ReduceBatch["Reduce batch_size"]
    ReduceBatch --> TrainingStart
    
    TrainingStart --> |"No Error"| MonitorLoss["Monitor Loss Values"]
    MonitorLoss --> |"Unstable/High Loss"| CheckLR["Check Learning Rate"]
    CheckLR --> AdjustLR["Adjust Learning Rate"]
    AdjustLR --> TrainingStart
    
    MonitorLoss --> |"Loss Decreasing"| MonitorSteps["Monitor Training Steps"]
    MonitorSteps --> |"Enough Steps"| ModelQuality["Evaluate Model Quality"]
    ModelQuality --> |"Poor Quality"| MoreTraining["Continue Training"]
    MoreTraining --> MonitorSteps
    
    ModelQuality --> |"Good Quality"| Complete["Training Complete"]
```

Sources: [README.md:284-300](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:348-365](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Common Training Problems

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA out of memory | Batch size too large | Reduce `batch_size` in config.json |
| Poor convergence | Learning rate issues | Adjust learning rate |
| Electrical artifacts in audio | Training instability | Try shallow diffusion or continue training |
| Training stopped unexpectedly | Hardware limitations | Reduce batch size, ensure proper cooling |
| Diffusion model training issues | Duration parameter too long | Make sure `duration` in diffusion.yaml is smaller than the shortest audio in your dataset |

Sources: [README.md:284-300](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:348-365](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Inference Issues

### Inference Pipeline and Common Issues

```mermaid
flowchart TD
    Start["Inference Start"] --> ModelLoad["Load Model"]
    ModelLoad --> |"Error"| ModelError["Model Path/Format Issue"]
    ModelError --> CheckModel["Check Model Path/Format"]
    CheckModel --> ModelLoad
    
    ModelLoad --> |"Success"| InputProcess["Process Input Audio"]
    InputProcess --> |"Error"| InputError["Input Audio Issue"]
    InputError --> CheckInput["Check Input Format/Length"]
    CheckInput --> InputProcess
    
    InputProcess --> |"Success"| F0Extract["F0 Extraction"]
    F0Extract --> |"Poor F0"| F0Issue["F0 Extraction Issue"]
    F0Issue --> ChangeF0["Change F0 Predictor"]
    ChangeF0 --> F0Extract
    
    F0Extract --> |"Success"| ContentExtract["Content Extraction"]
    ContentExtract --> |"Error"| ContentIssue["Encoder Issue"]
    ContentIssue --> CheckEncoder["Check Encoder Model"]
    CheckEncoder --> ContentExtract
    
    ContentExtract --> |"Success"| Conversion["Voice Conversion"]
    Conversion --> |"Poor Quality"| QualityIssue["Conversion Quality Issue"]
    QualityIssue --> TryEnhance["Try NSF-HIFIGAN or Shallow Diffusion"]
    TryEnhance --> Conversion
    
    Conversion --> |"Success"| Complete["Inference Complete"]
```

Sources: [README.md:366-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Audio Quality Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Electrical/robotic sounds | Model insufficiently trained | Use shallow diffusion with `-shd` flag |
| Pitch issues in singing | Auto-predict f0 enabled | Disable `-a` flag for singing conversion |
| Audio cuts or gaps | Processing issues at segment boundaries | Increase `-lg` parameter (linear gradient) |
| Mispronunciations | Excessive cluster ratio | Reduce cluster_infer_ratio to balance pronunciation and timbre |
| Overall poor quality | Insufficient model training | Try NSF-HIFIGAN enhancer with `-eh` flag |

Sources: [README.md:376-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Whisper-PPG Specific Issues

When using Whisper-PPG as speech encoder, always set `--clip` to 25 and `-lg` to 1, otherwise inference will fail.

Sources: [README.md:403-404](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Feature-Specific Issues

### Cluster-Based Timbre Leakage Control Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Unclear pronunciation | Cluster ratio too high | Reduce `cluster_infer_ratio` (try 0.3 instead of 0.5) |
| Too much source timbre leakage | Cluster ratio too low | Increase `cluster_infer_ratio` (try 0.7 instead of 0.5) |
| Cluster model errors | Incorrect model path | Check path in `cluster_model_path` |

Sources: [README.md:415-427](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Feature Retrieval Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Slow inference | Feature retrieval overhead | Decrease `cluster_infer_ratio` or disable feature retrieval |
| Feature retrieval errors | Missing index | Run `train_index.py` to generate feature index |
| Poor retrieval quality | Insufficient training data | Add more training data and regenerate index |

Sources: [README.md:429-445](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Shallow Diffusion Issues

```mermaid
flowchart TD
    Start["Shallow Diffusion Issues"] --> ModelCheck["Check Diffusion Model"]
    ModelCheck --> |"Missing"| DownloadModel["Download/Train Diffusion Model"]
    DownloadModel --> ModelCheck
    
    ModelCheck --> |"Present"| ConfigCheck["Check Diffusion Config"]
    ConfigCheck --> |"Invalid"| FixConfig["Correct Config Path"]
    FixConfig --> ConfigCheck
    
    ConfigCheck --> |"Valid"| StepCheck["Check k_step Parameter"]
    StepCheck --> |"Too Low"| IncreaseStep["Increase k_step (closer to diffusion result)"]
    IncreaseStep --> Retry["Retry Inference"]
    
    StepCheck --> |"Too High"| DecreaseStep["Decrease k_step (closer to sovits result)"]
    DecreaseStep --> Retry
    
    StepCheck --> |"Optimal"| EncodingCheck["Try Adjusting second_encoding"]
    EncodingCheck --> |"Enabled"| DisableEncoding["Try Disabling second_encoding"]
    DisableEncoding --> Retry
    
    EncodingCheck --> |"Disabled"| EnableEncoding["Try Enabling second_encoding"]
    EnableEncoding --> Retry
    
    Retry --> EvaluateResults["Evaluate Results"]
    EvaluateResults --> |"Poor Quality"| AdjustParameters["Adjust Parameters Again"]
    AdjustParameters --> Retry
    
    EvaluateResults --> |"Good Quality"| Complete["Issue Resolved"]
```

Sources: [README.md:392-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Frequently Asked Questions

### General Questions

#### What is the difference between so-vits-svc and VITS?
so-vits-svc is specifically designed for Singing Voice Conversion (SVC), while VITS is for Text-to-Speech (TTS). They use similar architectures but serve different purposes. so-vits-svc preserves the pitch and intonations of the original audio, which is crucial for singing conversion.

Sources: [README.md:20-22](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### What Python version should I use?
Python 3.8.9 is recommended for stable operation of this project.

Sources: [README.md:75-76](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### How much training data do I need?
There's no strict requirement, but generally:
- 10-20 minutes: Minimum for basic voice characteristics
- 30-60 minutes: Good for stable results
- 1+ hour: Better for high-quality conversions

#### How long should I train the model?
Training duration depends on your dataset size and quality. Monitor the loss values and validation samples. Training typically requires 30k-100k steps for good results, but this varies based on dataset size and complexity.

### Speech Encoders

#### Which speech encoder should I use?
The default `vec768l12` (ContentVec) is recommended for most cases. Other options include:
- `hubertsoft`: Alternative with different characteristics
- `whisper-ppg`: Good for multilingual support
- `cnhubertlarge`: Optimized for Chinese language
- `wavlmbase+`: Another alternative with unique characteristics

Sources: [README.md:127-141](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### Why does inference fail with Whisper-PPG encoder?
When using Whisper-PPG, you must set `--clip` to 25 and `-lg` to 1. This is because Whisper-PPG has different constraints on input sequence length.

Sources: [README.md:403-404](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### F0 (Pitch) Predictors

#### Which F0 predictor should I use?
- `rmvpe`: Recommended for general use (default)
- `crepe`: Best for noisy datasets but slower
- `dio` or `harvest`: Faster but less accurate
- `pm`: Fast with decent quality
- `fcpe`: Fast, designed for real-time conversion

Sources: [README.md:313-326](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### Why is the pitch wrong in my converted singing?
If you enabled auto pitch prediction (`-a` flag), disable it for singing conversion as it often causes serious pitch issues in singing. This feature is only useful for speech conversion.

Sources: [README.md:410-413](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Quality Enhancement

#### How can I improve the quality of the converted voice?
Several options:
1. Use shallow diffusion (`-shd` flag)
2. Try NSF-HIFIGAN enhancer (`-eh` flag, not recommended with well-trained models)
3. Adjust cluster inference ratio for better timbre vs. pronunciation balance
4. Use feature retrieval instead of clustering
5. Try different F0 predictors

Sources: [README.md:386-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### What causes "electrical" sounds in the output?
Electrical or robotic artifacts can be caused by:
1. Insufficient model training
2. Issues with the dataset quality
3. Inadequate preprocessing
Solutions:
1. Train the model longer
2. Use shallow diffusion
3. Improve dataset quality and preprocessing

Sources: [README.md:392-393](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Model and Deployment

#### How do I reduce the size of my trained model?
Use the model compression script to remove training data from the model:
```
python compress_model.py -c="configs/config.json" -i="logs/44k/G_30400.pth" -o="logs/44k/release.pth"
```
This reduces model size by approximately 2/3.

Sources: [README.md:446-457](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### How can I deploy the model for faster inference?
Export the model to ONNX format using `onnx_export.py`. ONNX format allows for faster inference and easier deployment:
1. Create a folder structure as described in the README
2. Rename your model to `model.pth` and config to `config.json`
3. Update the project path in the script
4. Run the export script

Sources: [README.md:492-505](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Legal and Usage Questions

#### Can I use this for commercial purposes?
The project is licensed under AGPL 3.0, which requires derivative works to be open-sourced. For commercial use, please review the license carefully and ensure you understand its implications. Additionally, consider the legal issues regarding voice rights and permissions.

Sources: [README.md:35-44](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### Can I use copyrighted songs or voices for training?
The project maintainers explicitly warn against using unauthorized datasets. You are responsible for ensuring you have the right to use any training data. Using copyrighted material without permission may lead to legal issues.

Sources: [README.md:37-38](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### How should I credit the original audio when sharing?
Any content created using this model should clearly specify the input source in its description. If you use someone else's audio, provide a clear link to the original. If you use your own vocals or those generated by another voice synthesis engine, state this in your introduction.

Sources: [README.md:42](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)