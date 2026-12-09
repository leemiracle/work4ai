<!-- source: DeepWiki mcp.deepwiki.com · repo jik876/hifi-gan · page 2 Model Architecture · fetched 2026-12-09 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the HiFi-GAN architecture, explaining its core components and their interactions. HiFi-GAN is a Generative Adversarial Network designed for high-fidelity speech synthesis, capable of efficiently generating raw waveforms from mel-spectrograms. For detailed information about specific components, see [Generator Models](#2.1) and [Discriminator Models](#2.2). For information about the training process and loss functions, see [Loss Functions](#2.3) and [Training Process](#4).

## High-Level Architecture

HiFi-GAN follows a generative adversarial network (GAN) architecture with specialized components for audio generation. The system consists of three main components:

1. **Generator** - Transforms mel-spectrograms into raw audio waveforms
2. **Multi-Period Discriminator (MPD)** - Evaluates audio quality by analyzing different periodic patterns
3. **Multi-Scale Discriminator (MSD)** - Evaluates audio quality at multiple scales

The system operates in an adversarial manner, with the generator attempting to create audio indistinguishable from real audio, while the discriminators try to differentiate between real and generated audio.

```mermaid
flowchart TD
    subgraph "HiFi-GAN Architecture"
        mel["Mel-Spectrogram"] --> generator["Generator (V1/V2/V3)"]
        generator --> audio["Generated Audio"]
        
        audio --> mpd["Multi-Period Discriminator"]
        real["Real Audio"] --> mpd
        
        audio --> msd["Multi-Scale Discriminator"]
        real --> msd
        
        mpd --> loss["Loss Functions"]
        msd --> loss
        loss --> generator
    end
```

Sources: [README.md:9-20](), [train.py:32-35]()

## Generator Architecture

The generator is the core component responsible for transforming mel-spectrograms into audio waveforms. HiFi-GAN offers three generator variants (V1, V2, V3) with different architectures and efficiency/quality trade-offs.

Each generator follows a similar pattern:
1. Initial convolutional layer to process the mel-spectrogram input
2. Multiple upsampling layers to increase temporal resolution
3. Multiple residual blocks (MRF - Multi-Receptive Field Fusion) to capture various receptive field sizes
4. Final convolutional layer to produce the waveform

### Generator Variants and Configurations

HiFi-GAN offers three generator configurations with different parameter counts and computational requirements:

```mermaid
flowchart LR
    subgraph "Generator Variants"
        v1["Generator V1
        (Highest Quality)"]
        v2["Generator V2
        (Medium)"]
        v3["Generator V3
        (Lightweight)"]
    end
    
    config["Configuration Files
    (config_v1.json, config_v2.json, config_v3.json)"] --> v1
    config --> v2
    config --> v3
```

Sources: [README.md:37-38](), [train.py:32]()

### Generator Data Flow

```mermaid
flowchart LR
    subgraph "Generator Architecture"
        input["Mel-Spectrogram
        Input"] --> conv1["Initial Conv"]
        conv1 --> up["Upsampling Layers"]
        up --> mrf["Multi-Receptive Field
        Fusion Modules"]
        mrf --> out["Output Conv"]
        out --> wave["Audio Waveform"]
    end
```

Sources: [train.py:122-124]()

## Discriminator Architectures

HiFi-GAN employs two complementary discriminator architectures to provide comprehensive feedback to the generator.

### Multi-Period Discriminator (MPD)

The Multi-Period Discriminator analyzes audio using multiple periods to capture different periodic patterns present in speech signals. This design is motivated by the fact that speech audio consists of sinusoidal signals with various periods.

```mermaid
flowchart TD
    subgraph "Multi-Period Discriminator (MPD)"
        audio["Audio Input"] --> p1["Period 
        Subgroup 1"]
        audio --> p2["Period 
        Subgroup 2"]
        audio --> p3["Period 
        Subgroup 3"]
        audio --> p4["Period 
        Subgroup N"]
        
        p1 --> d1["Discriminator 1"]
        p2 --> d2["Discriminator 2"]
        p3 --> d3["Discriminator 3"]
        p4 --> d4["Discriminator N"]
        
        d1 --> out["Outputs &
        Feature Maps"]
        d2 --> out
        d3 --> out
        d4 --> out
    end
```

Sources: [train.py:129-130](), [README.md:14-15]()

### Multi-Scale Discriminator (MSD)

The Multi-Scale Discriminator evaluates audio at different resolutions by operating on different downsampled versions of the input. This allows it to capture both fine-grained and coarse structures in the audio.

```mermaid
flowchart TD
    subgraph "Multi-Scale Discriminator (MSD)"
        audio["Audio Input"] --> s1["Original Scale"]
        audio --> s2["Downsampled x2"]
        audio --> s3["Downsampled x4"]
        
        s1 --> d1["Discriminator 1"]
        s2 --> d2["Discriminator 2"]
        s3 --> d3["Discriminator 3"]
        
        d1 --> out["Outputs &
        Feature Maps"]
        d2 --> out
        d3 --> out
    end
```

Sources: [train.py:133-134]()

## Training Data Flow

The following diagram illustrates how data flows through the system during training:

```mermaid
flowchart LR
    subgraph "Training Data Flow"
        mel["Mel-Spectrogram"] --> gen["Generator"]
        gen --> y_g_hat["Generated Audio"]
        y_g_hat --> y_g_hat_mel["Generated Mel-Spectrogram"]
        
        y_g_hat --> mpd["Multi-Period Discriminator"]
        real["Real Audio"] --> mpd
        
        y_g_hat --> msd["Multi-Scale Discriminator"]
        real --> msd
        
        y_g_hat_mel --> mel_loss["Mel-Spectrogram Loss"]
        real_mel["Real Mel-Spectrogram"] --> mel_loss
        
        mpd --> disc_loss_f["MPD Loss"]
        msd --> disc_loss_s["MSD Loss"]
        
        mpd --> fm_loss_f["MPD Feature Matching Loss"]
        msd --> fm_loss_s["MSD Feature Matching Loss"]
        
        mel_loss --> gen_loss["Generator Loss"]
        fm_loss_f --> gen_loss
        fm_loss_s --> gen_loss
        disc_loss_f --> gen_loss
        disc_loss_s --> gen_loss
    end
```

Sources: [train.py:114-156]()

## Code to Architecture Mapping

The following diagram maps the key architectural components to their corresponding code entities:

```mermaid
classDiagram
    class Generator {
        +forward(x)
    }
    
    class MultiPeriodDiscriminator {
        +forward(y, y_hat)
    }
    
    class MultiScaleDiscriminator {
        +forward(y, y_hat)
    }
    
    class TrainingPipeline {
        +MelDataset
        +feature_loss()
        +generator_loss()
        +discriminator_loss()
    }
    
    Generator --> TrainingPipeline : used in
    MultiPeriodDiscriminator --> TrainingPipeline : used in
    MultiScaleDiscriminator --> TrainingPipeline : used in
```

Sources: [train.py:32-35](), [train.py:17-18]()

## Configuration System

HiFi-GAN provides three configuration files (`config_v1.json`, `config_v2.json`, and `config_v3.json`) that define the architecture and training parameters for each model variant. These configuration files contain settings for:

- Upsampling rates and kernel sizes
- Residual block configurations
- Mel-spectrogram parameters (FFT size, number of mel bands, etc.)
- Training parameters (batch size, learning rate, etc.)

The configuration is loaded and used to instantiate the appropriate generator model during training.

```mermaid
flowchart LR
    subgraph "Configuration System"
        config_json["config_v1/v2/v3.json"] --> parser["JSON Parser"]
        parser --> config["Configuration Object"]
        config --> generator["Generator Instantiation"]
    end
```

Sources: [train.py:248-252](), [README.md:35-38]()

## Interaction Between Components During Training

The following table summarizes the key interactions between components during training:

| Step | Process | Code Reference |
|------|---------|----------------|
| 1 | Load mel-spectrogram input | [train.py:116-120]() |
| 2 | Generate audio waveform with Generator | [train.py:122]() |
| 3 | Convert generated audio to mel-spectrogram | [train.py:123-124]() |
| 4 | Process with Multi-Period Discriminator | [train.py:129-130]() |
| 5 | Process with Multi-Scale Discriminator | [train.py:133-134]() |
| 6 | Calculate discriminator losses | [train.py:136-139]() |
| 7 | Calculate mel-spectrogram loss | [train.py:145]() |
| 8 | Calculate feature matching losses | [train.py:149-150]() |
| 9 | Calculate generator adversarial losses | [train.py:151-152]() |
| 10 | Update Generator | [train.py:153-156]() |

Sources: [train.py:114-156]()

## Model Instantiation

During initialization, the Generator and Discriminator models are created and optionally loaded from checkpoints:

```mermaid
flowchart TD
    subgraph "Model Instantiation"
        config["Configuration Loading"] --> gen_init["Generator Initialization"]
        config --> mpd_init["MPD Initialization"]
        config --> msd_init["MSD Initialization"]
        
        checkpoint["Checkpoint Loading (Optional)"] --> gen_load["Load Generator Weights"]
        checkpoint --> mpd_load["Load MPD Weights"]
        checkpoint --> msd_load["Load MSD Weights"]
        
        gen_init --> train["Training Loop"]
        mpd_init --> train
        msd_init --> train
        gen_load --> train
        mpd_load --> train
        msd_load --> train
    end
```

Sources: [train.py:32-56]()

This architecture ensures efficient training and high-quality audio synthesis across various use cases, from high-fidelity studio applications to lightweight on-device implementations.

---

