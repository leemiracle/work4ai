<!-- source: DeepWiki mcp.deepwiki.com · repo jik876/hifi-gan · page 1 HiFi-GAN Overview · fetched 2026-12-09 -->

# HiFi-GAN Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [validation_loss.png](validation_loss.png)

</details>



HiFi-GAN is a Generative Adversarial Network (GAN) designed for efficient and high-fidelity speech synthesis, developed to transform mel-spectrograms into audio waveforms. This document provides a comprehensive overview of the HiFi-GAN system, its architecture, key components, and capabilities. For installation instructions, see [Installation and Requirements](#1.1), and for code organization details, see [Project Structure](#1.2).

## Purpose and Capabilities

HiFi-GAN addresses the challenge of generating high-quality speech waveforms with efficient computation. The system achieves:

- High-fidelity audio generation comparable to autoregressive and flow-based models
- Significantly faster synthesis speed (167.9× real-time on V100 GPU for high-fidelity mode)
- Efficient CPU inference (13.4× real-time with the small footprint version)
- Effective modeling of periodic patterns in audio signals
- Generalizability to unseen speakers and different voice characteristics

Sources: [README.md:1-22]()

## System Architecture

The HiFi-GAN system consists of three primary components that work together in a GAN framework:

**Diagram: HiFi-GAN Core Architecture**
```mermaid
flowchart TD
    subgraph "Input"
        mel["Mel-Spectrogram"]
    end
    
    subgraph "Core Components"
        gen["Generator (V1/V2/V3)"]
        mpd["Multi-Period Discriminator (MPD)"]
        msd["Multi-Scale Discriminator (MSD)"]
    end
    
    subgraph "Output"
        wave["Audio Waveform"]
    end
    
    mel --> gen
    gen --> wave
    wave --> mpd
    wave --> msd
    mpd --> loss["Adversarial & Feature Matching Loss"]
    msd --> loss
    loss --> gen
```

Sources: [README.md:9-20]()

### Generator

The generator transforms mel-spectrograms into raw audio waveforms. HiFi-GAN offers three generator variants with different architectures and efficiency trade-offs:

- **V1**: The full model with highest audio quality
- **V2**: Medium-sized model balancing quality and efficiency
- **V3**: Small footprint model optimized for CPU inference

Each generator uses a combination of transposed convolutions for upsampling and multi-receptive field fusion (MRF) to capture patterns at various scales.

### Multi-Period Discriminator (MPD)

The MPD evaluates the realism of generated audio by analyzing various periodic patterns. It consists of multiple sub-discriminators, each operating on audio samples with a specific period, enabling the model to focus on different frequency components of the signal.

### Multi-Scale Discriminator (MSD)

The MSD complements the MPD by analyzing the generated audio at multiple resolutions. It applies average pooling with different factors to downsample the audio, helping the generator focus on improving quality at different time scales.

Sources: [README.md:9-20]()

## Data Flow: Training and Inference

HiFi-GAN has distinct pipelines for training and inference:

**Diagram: HiFi-GAN Training Process**
```mermaid
flowchart LR
    subgraph "Data Preparation"
        audio["Audio Files"] --> wavs["LJSpeech-1.1/wavs"]
        wavs --> dataset["MelDataset"]
        dataset --> loader["DataLoader"]
    end
    
    subgraph "Model Configuration"
        config["config_v1/v2/v3.json"] --> modelParams["Model Parameters"]
    end
    
    subgraph "Training Process"
        loader --> realAudio["Real Audio"]
        loader --> melSpec["Mel-Spectrogram"]
        melSpec --> generator["Generator"]
        generator --> synthAudio["Synthesized Audio"]
        synthAudio --> synthMel["Synthesized Mel"]
        
        realAudio --> mpdReal["MPD (Real)"]
        synthAudio --> mpdFake["MPD (Fake)"]
        realAudio --> msdReal["MSD (Real)"]
        synthAudio --> msdFake["MSD (Fake)"]
        
        mpdReal --> discLoss["Discriminator Loss"]
        mpdFake --> discLoss
        msdReal --> discLoss
        msdFake --> discLoss
        
        mpdFake --> genAdvLoss["Generator Adversarial Loss"]
        msdFake --> genAdvLoss
        synthMel --> melLoss["Mel-Spectrogram Loss"]
        mpdFake --> featLoss["Feature Matching Loss"]
        msdFake --> featLoss
        
        melLoss --> totalGenLoss["Total Generator Loss"]
        genAdvLoss --> totalGenLoss
        featLoss --> totalGenLoss
    end
    
    subgraph "Checkpointing"
        totalGenLoss --> valLoss["Validation Loss"]
        valLoss --> checkpoint["Save to cp_hifigan/"]
    end
```

**Diagram: HiFi-GAN Inference Process**
```mermaid
flowchart LR
    subgraph "Inference from WAV (inference.py)"
        testFiles["test_files/"] --> audioLoad["Load WAV Files"]
        audioLoad --> melExtract["Extract Mel-Spectrogram"]
    end
    
    subgraph "Inference from Mel (inference_e2e.py)"
        testMel["test_mel_files/"] --> melLoad["Load Mel-Spectrogram"]
    end
    
    subgraph "Generation Process"
        melExtract --> generator["Generator"]
        melLoad --> generator
        checkpoint["Pretrained Generator Checkpoint"] --> generator
        generator --> synthAudio["Synthesized Audio"]
        synthAudio --> saveWav["Save to generated_files/"]
    end
```

Sources: [README.md:33-99]()

## Training Process

Training HiFi-GAN involves the following key steps:

1. **Data Preparation**: Audio files from datasets like LJSpeech are loaded and processed into mel-spectrograms
2. **Generator Training**: The generator learns to convert mel-spectrograms to audio that can fool the discriminators
3. **Discriminator Training**: Both MPD and MSD learn to distinguish between real and generated audio
4. **Loss Calculation**: Multiple loss components are combined to guide the training:
   - Mel-spectrogram loss (L1 distance between real and synthesized mel-spectrograms)
   - Adversarial loss (how well the generator fools the discriminators)
   - Feature matching loss (L1 distance between feature maps of real and fake audio in discriminators)

Training can be started with a single command specifying the configuration file:

```
python train.py --config config_v1.json
```

Sources: [README.md:33-42](), [validation_loss.png:1]()

## Inference Methods

HiFi-GAN supports two primary inference modes:

### Direct Audio Processing (inference.py)
Takes audio files as input, converts them to mel-spectrograms internally, then generates new audio. This is useful for audio-to-audio transformation:

```
python inference.py --checkpoint_file [generator checkpoint file path]
```

### End-to-End Inference (inference_e2e.py)
Takes pre-generated mel-spectrograms as input and converts them to audio. This allows integration with text-to-speech systems:

```
python inference_e2e.py --checkpoint_file [generator checkpoint file path]
```

Sources: [README.md:80-99]()

## Configuration System

HiFi-GAN uses JSON configuration files to define model architecture and training parameters:

| Configuration File | Generator Version | Description |
|--------------------|-------------------|-------------|
| config_v1.json | V1 | Full model with highest quality |
| config_v2.json | V2 | Medium model with balanced performance |
| config_v3.json | V3 | Small footprint model for CPU inference |

Key configuration parameters include:
- Resblock architectures and kernel sizes
- Upsampling rates and methods
- Mel-spectrogram parameters (n_fft, hop size)
- Training parameters (batch size, learning rate)

Sources: [README.md:37-39]()

## Pretrained Models

HiFi-GAN provides several pretrained models for different use cases:

| Model Type | Generator | Dataset | Fine-Tuned | Purpose |
|------------|-----------|---------|------------|---------|
| LJ_V1/V2/V3 | V1/V2/V3 | LJSpeech | No | General speech synthesis |
| LJ_FT_T2_V1/V2/V3 | V1/V2/V3 | LJSpeech | Yes (Tacotron2) | End-to-end TTS integration |
| VCTK_V1/V2/V3 | V1/V2/V3 | VCTK | No | Multi-speaker capability |
| UNIVERSAL_V1 | V1 | Universal | No | Base for transfer learning |

Sources: [README.md:44-62]()

## Fine-Tuning Process

HiFi-GAN can be fine-tuned on mel-spectrograms from other systems (like Tacotron2) to optimize compatibility:

1. Generate mel-spectrograms using the target system
2. Place the generated mel-spectrograms in the `ft_dataset` folder
3. Run fine-tuning with the appropriate configuration:
   ```
   python train.py --fine_tuning True --config config_v1.json
   ```

This process allows HiFi-GAN to adapt to the specific characteristics of mel-spectrograms produced by different upstream models.

Sources: [README.md:64-77]()

## Integration with TTS Systems

HiFi-GAN can serve as a vocoder in end-to-end text-to-speech pipelines, working with:
- Tacotron2 (explicitly supported with fine-tuned models)
- Glow-TTS
- Other mel-spectrogram generation models

The integration workflow typically involves:
1. Text-to-mel generation using a TTS model
2. Mel-to-audio conversion using HiFi-GAN inference_e2e.py

Sources: [README.md:90-99]()

---

