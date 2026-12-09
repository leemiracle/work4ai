<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 7 Model Components · fetched 2026-12-09 -->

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

