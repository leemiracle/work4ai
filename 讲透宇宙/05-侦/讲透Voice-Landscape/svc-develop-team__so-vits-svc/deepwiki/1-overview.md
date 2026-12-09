<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 1 Overview · fetched 2026-12-09 -->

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

