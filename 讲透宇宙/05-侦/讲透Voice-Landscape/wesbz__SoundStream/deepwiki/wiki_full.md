# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to the SoundStream repository, explaining its purpose as a neural audio codec implementation and the high-level organization of the system. This overview covers the core functionality, architectural components, and implementation scope. For detailed information about specific components, see [Architecture Overview](#2), [SoundStream Generator](#3), [Discriminators](#4), and [Training System](#6).

## What is SoundStream

SoundStream is an end-to-end neural audio codec that compresses and reconstructs audio waveforms using deep learning techniques. This implementation is based on the paper "SoundStream: An End-to-End Neural Audio Codec" and employs a generative adversarial network (GAN) architecture to achieve high-quality audio compression at low bitrates.

The system consists of three main components:
- A **generator** (`SoundStream`) that encodes audio into quantized latent representations and reconstructs it
- **Discriminators** that provide adversarial training signals for realistic audio generation
- A **training pipeline** that orchestrates the GAN training process

Sources: [README.md:1-28]()

## System Architecture Overview

The following diagram shows how the major system components map to the actual codebase structure:

#### SoundStream Codebase Architecture

```mermaid
graph TD
    subgraph "Data Layer"
        NSynthDataset["NSynthDataset<br/>(dataset.py)"]
        DataLoader["PyTorch DataLoader<br/>(main.py)"]
    end
    
    subgraph "Core Models (net.py)"
        SoundStream["SoundStream<br/>Main Generator"]
        Encoder["Encoder<br/>Audio → Latent"]
        ResidualVQ["ResidualVQ<br/>Vector Quantization"]
        Decoder["Decoder<br/>Latent → Audio"]
        WaveDiscriminator["WaveDiscriminator<br/>Time Domain Analysis"]  
        STFTDiscriminator["STFTDiscriminator<br/>Frequency Domain Analysis"]
    end
    
    subgraph "Training Orchestration"
        MainScript["main.py<br/>Training Loop"]
        LossFunctions["Loss Functions<br/>(main.py)"]
        Optimizers["Optimizers<br/>(main.py)"]
    end
    
    subgraph "External Dependencies"
        VectorQuantize["vector-quantize-pytorch<br/>RVQ Implementation"]
        TorchAudio["torchaudio<br/>Audio I/O"]
    end
    
    NSynthDataset --> DataLoader
    DataLoader --> MainScript
    
    MainScript --> SoundStream
    MainScript --> WaveDiscriminator
    MainScript --> STFTDiscriminator
    
    SoundStream --> Encoder
    Encoder --> ResidualVQ
    ResidualVQ --> Decoder
    
    SoundStream --> LossFunctions
    WaveDiscriminator --> LossFunctions
    STFTDiscriminator --> LossFunctions
    
    LossFunctions --> Optimizers
    Optimizers --> SoundStream
    Optimizers --> WaveDiscriminator
    Optimizers --> STFTDiscriminator
    
    ResidualVQ -.-> VectorQuantize
    NSynthDataset -.-> TorchAudio
```

Sources: [README.md:1-28](), architectural diagrams provided

## Core SoundStream Pipeline

The following diagram illustrates the audio processing pipeline using actual class names from the codebase:

#### SoundStream Audio Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        InputAudio["Input Audio<br/>Waveform Tensor"]
        CausalConv1d["CausalConv1d<br/>Initial Processing"]
    end
    
    subgraph "Encoder Pipeline"
        EncoderBlock1["EncoderBlock<br/>Downsample 2x"]
        EncoderBlock2["EncoderBlock<br/>Downsample 4x"] 
        EncoderBlock3["EncoderBlock<br/>Downsample 5x"]
        EncoderBlock4["EncoderBlock<br/>Downsample 8x"]
    end
    
    subgraph "Quantization"
        ResidualVQ["ResidualVQ<br/>Vector Quantization<br/>320x compression"]
    end
    
    subgraph "Decoder Pipeline"
        DecoderBlock1["DecoderBlock<br/>Upsample 8x"]
        DecoderBlock2["DecoderBlock<br/>Upsample 5x"]
        DecoderBlock3["DecoderBlock<br/>Upsample 4x"]
        DecoderBlock4["DecoderBlock<br/>Upsample 2x"]
        CausalConvTranspose1d["CausalConvTranspose1d<br/>Final Processing"]
    end
    
    subgraph "Discriminator Analysis"
        WaveDiscriminator["WaveDiscriminator<br/>Multi-scale Time Domain"]
        STFTDiscriminator["STFTDiscriminator<br/>Frequency Domain"]
    end
    
    InputAudio --> CausalConv1d
    CausalConv1d --> EncoderBlock1
    EncoderBlock1 --> EncoderBlock2
    EncoderBlock2 --> EncoderBlock3
    EncoderBlock3 --> EncoderBlock4
    EncoderBlock4 --> ResidualVQ
    
    ResidualVQ --> DecoderBlock1
    DecoderBlock1 --> DecoderBlock2
    DecoderBlock2 --> DecoderBlock3
    DecoderBlock3 --> DecoderBlock4
    DecoderBlock4 --> CausalConvTranspose1d
    
    InputAudio --> WaveDiscriminator
    CausalConvTranspose1d --> WaveDiscriminator
    InputAudio --> STFTDiscriminator
    CausalConvTranspose1d --> STFTDiscriminator
```

Sources: [README.md:1-28](), architectural diagrams provided

## Key Capabilities

The SoundStream implementation provides:

| Capability | Description |
|------------|-------------|
| **Audio Compression** | Encodes audio waveforms into quantized latent representations with 320x compression ratio |
| **High-Quality Reconstruction** | Uses adversarial training to maintain perceptual quality during reconstruction |
| **Multi-Scale Analysis** | Employs both time-domain (`WaveDiscriminator`) and frequency-domain (`STFTDiscriminator`) discrimination |
| **Causal Processing** | Implements causal convolutions for streaming-compatible processing |
| **Residual Vector Quantization** | Uses advanced quantization techniques via external `vector-quantize-pytorch` library |

Sources: [README.md:1-28]()

## Implementation Limitations

This implementation has several limitations compared to the original paper:

### Missing Features

| Feature | Status | Impact |
|---------|--------|--------|
| **Denoising** | Not implemented | No conditioning signal or Feature-wise Linear Modulation blocks |
| **Bitrate Scalability** | Not implemented | No quantizer dropout for variable bitrate control |

### Technical Constraints

- Built specifically for clean audio compression without noise reduction capabilities
- Fixed bitrate operation without dynamic scalability
- Requires NSynth dataset format for training data

Sources: [README.md:13-16]()

## External Dependencies

The implementation relies on several key external libraries:

- **vector-quantize-pytorch**: Provides the `ResidualVQ` implementation for vector quantization
- **torchaudio**: Handles audio file I/O and processing operations
- **PyTorch**: Core deep learning framework for model implementation and training

Sources: [README.md:9-10](), architectural diagrams provided

## Development Context

This implementation was built to serve specific research and development needs, focusing on the core SoundStream architecture while omitting certain advanced features from the original paper. The codebase is structured for experimentation and modification, with clear separation between data processing, model architecture, and training orchestration.

For detailed information about setting up the development environment, see [Development Setup](#8).

Sources: [README.md:11-12]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset.py](dataset.py)
- [main.py](main.py)
- [net.py](net.py)

</details>



## Purpose and Scope

This document presents the high-level system architecture of the SoundStream neural audio codec implementation. It covers the interaction between the core components: the generator model, discriminator networks, training orchestration, and data pipeline. 

For detailed information about the SoundStream generator internals, see [SoundStream Generator](#3). For discriminator implementation details, see [Discriminators](#4). For training system specifics, see [Training System](#6). For data loading mechanics, see [Data Pipeline](#7).

## System Components Overview

The SoundStream system consists of four primary architectural layers that work together to implement a neural audio codec with adversarial training.

### Core Architecture Components

```mermaid
graph TB
    subgraph "Data Layer"
        NSynthDataset["NSynthDataset"]
        DataLoaders["PyTorch DataLoaders"]
        CollateFunction["collate_fn"]
    end
    
    subgraph "Neural Network Layer (net.py)"
        subgraph "Generator Pipeline"
            SoundStream["SoundStream"]
            Encoder["Encoder"]
            ResidualVQ["ResidualVQ"]
            Decoder["Decoder"]
        end
        
        subgraph "Discriminator Networks"
            WaveDiscriminator["WaveDiscriminator"]
            STFTDiscriminator["STFTDiscriminator"]
            WaveDiscriminatorBlock["WaveDiscriminatorBlock"]
        end
        
        subgraph "Building Blocks"
            CausalConv1d["CausalConv1d"]
            CausalConvTranspose1d["CausalConvTranspose1d"]
            ResidualUnit["ResidualUnit"]
            EncoderBlock["EncoderBlock"]
            DecoderBlock["DecoderBlock"]
            ResidualUnit2d["ResidualUnit2d"]
        end
    end
    
    subgraph "Training Orchestration (main.py)"
        TrainingLoop["Training Loop"]
        LossFunctions["Loss Functions"]
        Optimizers["optimizer_g, optimizer_d"]
        CriterionFunctions["criterion_g, criterion_d"]
    end
    
    subgraph "External Dependencies"
        VectorQuantize["vector_quantize_pytorch.ResidualVQ"]
        TorchAudio["torchaudio"]
        PyTorchSTFT["torch.stft"]
    end
    
    %% Data flow connections
    NSynthDataset --> DataLoaders
    DataLoaders --> TrainingLoop
    CollateFunction --> DataLoaders
    
    %% Model architecture connections
    SoundStream --> Encoder
    SoundStream --> ResidualVQ
    SoundStream --> Decoder
    Encoder --> EncoderBlock
    Decoder --> DecoderBlock
    EncoderBlock --> ResidualUnit
    DecoderBlock --> ResidualUnit
    EncoderBlock --> CausalConv1d
    DecoderBlock --> CausalConvTranspose1d
    
    %% Discriminator connections
    WaveDiscriminator --> WaveDiscriminatorBlock
    STFTDiscriminator --> ResidualUnit2d
    
    %% Training connections
    TrainingLoop --> SoundStream
    TrainingLoop --> WaveDiscriminator
    TrainingLoop --> STFTDiscriminator
    TrainingLoop --> LossFunctions
    LossFunctions --> CriterionFunctions
    CriterionFunctions --> Optimizers
    
    %% External dependency connections
    ResidualVQ -.-> VectorQuantize
    NSynthDataset -.-> TorchAudio
    TrainingLoop -.-> PyTorchSTFT
```

**Sources:** [net.py:1-345](), [main.py:1-242](), [dataset.py:1-20]()

### Key Component Mapping

| System Component | Primary Classes | Location |
|------------------|----------------|----------|
| **Generator** | `SoundStream`, `Encoder`, `Decoder` | [net.py:145-161](), [net.py:101-121](), [net.py:123-142]() |
| **Discriminators** | `WaveDiscriminator`, `STFTDiscriminator` | [net.py:227-252](), [net.py:290-344]() |
| **Training** | Training loop, loss functions | [main.py:104-242](), [main.py:44-87]() |
| **Data Pipeline** | `NSynthDataset`, `DataLoader` | [dataset.py:6-19](), [main.py:34-42]() |

**Sources:** [net.py:145-252](), [net.py:290-344](), [main.py:34-87]()

## Data Flow Architecture

The system implements a complete neural audio codec pipeline from raw audio files to trained model outputs.

### End-to-End Data Flow

```mermaid
flowchart TD
    subgraph "Data Input Stage"
        AudioFiles["NSynth .wav files"]
        NSynthDataset_load["NSynthDataset.__getitem__()"]
        TorchAudioLoad["torchaudio.load()"]
    end
    
    subgraph "Batch Processing Stage"
        CollateFunction["collate_fn()"]
        PaddedBatch["Padded tensors + lengths"]
        DeviceTransfer["x.to(device)"]
    end
    
    subgraph "Generator Forward Pass"
        SoundStreamForward["soundstream(x)"]
        EncoderForward["encoder(x)"]
        QuantizerForward["quantizer(e)"]
        DecoderForward["decoder(quantized)"]
        GeneratedAudio["G_x"]
    end
    
    subgraph "Discriminator Processing"
        STFTTransform["torch.stft()"]
        STFTDiscForward["stft_disc(s_x), stft_disc(s_G_x)"]
        WaveDiscForward["wave_disc(x), wave_disc(G_x)"]
        FeatureExtraction["features_stft_disc_*, features_wave_disc_*"]
    end
    
    subgraph "Loss Computation"
        AdversarialGLoss["adversarial_g_loss()"]
        FeatureLoss["feature_loss()"]
        SpectralReconLoss["spectral_reconstruction_loss()"]
        AdversarialDLoss["adversarial_d_loss()"]
        CombinedLosses["criterion_g(), criterion_d()"]
    end
    
    subgraph "Optimization Step"
        GeneratorOptim["optimizer_g.step()"]
        DiscriminatorOptim["optimizer_d.step()"]
    end
    
    %% Flow connections
    AudioFiles --> NSynthDataset_load
    NSynthDataset_load --> TorchAudioLoad
    TorchAudioLoad --> CollateFunction
    CollateFunction --> PaddedBatch
    PaddedBatch --> DeviceTransfer
    
    DeviceTransfer --> SoundStreamForward
    SoundStreamForward --> EncoderForward
    EncoderForward --> QuantizerForward
    QuantizerForward --> DecoderForward
    DecoderForward --> GeneratedAudio
    
    DeviceTransfer --> STFTTransform
    GeneratedAudio --> STFTTransform
    STFTTransform --> STFTDiscForward
    DeviceTransfer --> WaveDiscForward
    GeneratedAudio --> WaveDiscForward
    STFTDiscForward --> FeatureExtraction
    WaveDiscForward --> FeatureExtraction
    
    FeatureExtraction --> AdversarialGLoss
    FeatureExtraction --> FeatureLoss
    DeviceTransfer --> SpectralReconLoss
    GeneratedAudio --> SpectralReconLoss
    FeatureExtraction --> AdversarialDLoss
    
    AdversarialGLoss --> CombinedLosses
    FeatureLoss --> CombinedLosses
    SpectralReconLoss --> CombinedLosses
    AdversarialDLoss --> CombinedLosses
    
    CombinedLosses --> GeneratorOptim
    CombinedLosses --> DiscriminatorOptim
```

**Sources:** [main.py:112-151](), [main.py:30-32](), [dataset.py:18-19]()

## Core Component Relationships

### Generator Architecture Pipeline

The `SoundStream` class implements the core encoder-quantizer-decoder architecture:

```mermaid
graph LR
    subgraph "SoundStream Forward Pass"
        InputAudio["Input Audio x"]
        EncoderOutput["Encoder output e"]
        QuantizedOutput["Quantized latents"]
        DecoderOutput["Reconstructed audio G_x"]
    end
    
    subgraph "Internal Components"
        EncoderClass["self.encoder (Encoder)"]
        QuantizerClass["self.quantizer (ResidualVQ)"]
        DecoderClass["self.decoder (Decoder)"]
    end
    
    InputAudio --> EncoderClass
    EncoderClass --> EncoderOutput
    EncoderOutput --> QuantizerClass
    QuantizerClass --> QuantizedOutput
    QuantizedOutput --> DecoderClass
    DecoderClass --> DecoderOutput
```

The generator uses hierarchical downsampling and upsampling through `EncoderBlock` and `DecoderBlock` components that achieve 320x compression ratio via strides of [2, 4, 5, 8].

**Sources:** [net.py:156-160](), [net.py:108-114](), [net.py:130-136]()

### Discriminator Dual-Architecture

The system employs two complementary discriminators operating in different domains:

| Discriminator | Domain | Key Classes | Architecture |
|---------------|---------|-------------|--------------|
| **Wave-based** | Time domain | `WaveDiscriminator`, `WaveDiscriminatorBlock` | Multi-scale with 3 downsampling levels |
| **STFT-based** | Frequency domain | `STFTDiscriminator`, `ResidualUnit2d` | 2D convolutions on STFT spectrograms |

**Sources:** [net.py:227-252](), [net.py:290-344]()

### Training Orchestration Integration

The training system coordinates all components through a unified interface:

```mermaid
sequenceDiagram
    participant TL as "Training Loop"
    participant SS as "soundstream"
    participant WD as "wave_disc" 
    participant SD as "stft_disc"
    participant LF as "Loss Functions"
    participant OG as "optimizer_g"
    participant OD as "optimizer_d"
    
    TL->>SS: "Forward pass: soundstream(x)"
    SS->>TL: "Generated audio G_x"
    
    TL->>WD: "Extract features: wave_disc(x), wave_disc(G_x)"
    TL->>SD: "Extract features: stft_disc(s_x), stft_disc(s_G_x)"
    
    WD->>LF: "Wave domain features"
    SD->>LF: "STFT domain features"
    
    LF->>TL: "criterion_g loss"
    TL->>OG: "optimizer_g.step()"
    
    LF->>TL: "criterion_d loss"
    TL->>OD: "optimizer_d.step()"
```

The training loop implements alternating optimization where generator and discriminator updates are performed sequentially within each batch iteration.

**Sources:** [main.py:131-150](), [main.py:89-93]()

## System Configuration Parameters

The architecture uses the following key hyperparameters defined in `main.py`:

| Parameter | Value | Purpose | Location |
|-----------|--------|---------|-----------|
| `LAMBDA_ADV` | 1 | Adversarial loss weight | [main.py:15]() |
| `LAMBDA_FEAT` | 100 | Feature matching loss weight | [main.py:16]() |
| `LAMBDA_REC` | 1 | Spectral reconstruction loss weight | [main.py:17]() |
| `C, D, n_q, codebook_size` | 1, 1, 1, 1 | SoundStream model dimensions | [main.py:21]() |
| `num_D, downsampling_factor` | 3, 2 | Wave discriminator configuration | [main.py:22]() |

**Sources:** [main.py:15-24]()

---

# Page: SoundStream Generator

# SoundStream Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [net.py](net.py)

</details>



This document provides a comprehensive technical overview of the SoundStream Generator, the core neural audio codec model that performs end-to-end audio compression and reconstruction. The SoundStream Generator implements an encoder-quantizer-decoder architecture that compresses raw audio waveforms into discrete latent representations and reconstructs them back to audio.

For information about the discriminator networks used during training, see [Discriminators](#4). For details about the individual building blocks and neural network components, see [Building Blocks and Components](#5). For the complete training pipeline, see [Training System](#6).

## Architecture Overview

The SoundStream Generator follows a three-stage pipeline: encoding, quantization, and decoding. The system achieves high compression ratios by progressively downsampling audio through the encoder, quantizing the latent representation, and then upsampling through the decoder to reconstruct the original audio.

```mermaid
graph TD
    Input["Raw Audio Waveform"] --> Encoder["Encoder"]
    Encoder --> Latent["Latent Representation (D dimensions)"]
    Latent --> Quantizer["ResidualVQ Quantizer"]
    Quantizer --> Quantized["Quantized Latent"]
    Quantized --> Decoder["Decoder"]
    Decoder --> Output["Reconstructed Audio"]
    
    subgraph "Encoder Details"
        E1["CausalConv1d (1→C channels)"]
        E2["EncoderBlock (stride=2)"]
        E3["EncoderBlock (stride=4)"]
        E4["EncoderBlock (stride=5)"]
        E5["EncoderBlock (stride=8)"]
        E6["CausalConv1d (16C→D channels)"]
    end
    
    subgraph "Decoder Details"
        D1["CausalConv1d (D→16C channels)"]
        D2["DecoderBlock (stride=8)"]
        D3["DecoderBlock (stride=5)"]
        D4["DecoderBlock (stride=4)"]
        D5["DecoderBlock (stride=2)"]
        D6["CausalConv1d (C→1 channels)"]
    end
    
    Encoder -.-> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 --> E5
    E5 --> E6
    
    Decoder -.-> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
```

Sources: [net.py:145-161](), [net.py:101-121](), [net.py:123-143]()

## SoundStream Model Class

The `SoundStream` class serves as the main neural audio codec model, orchestrating the encoder-quantizer-decoder pipeline. The model is parameterized by four key hyperparameters that control its capacity and compression characteristics.

```mermaid
classDiagram
    class SoundStream {
        +encoder: Encoder
        +quantizer: ResidualVQ
        +decoder: Decoder
        +__init__(C, D, n_q, codebook_size)
        +forward(x) torch.Tensor
    }
    
    class Encoder {
        +layers: nn.Sequential
        +__init__(C, D)
        +forward(x) torch.Tensor
    }
    
    class ResidualVQ {
        +num_quantizers: int
        +dim: int
        +codebook_size: int
        +forward(x) tuple
    }
    
    class Decoder {
        +layers: nn.Sequential
        +__init__(C, D)
        +forward(x) torch.Tensor
    }
    
    SoundStream --> Encoder
    SoundStream --> ResidualVQ
    SoundStream --> Decoder
```

The `SoundStream` constructor accepts four parameters:
- `C`: Base channel multiplier controlling model capacity
- `D`: Latent dimension size
- `n_q`: Number of quantizer layers in ResidualVQ
- `codebook_size`: Size of each quantizer codebook

The forward pass implements the complete compression-decompression pipeline in [net.py:156-161]():
```python
def forward(self, x):
    e = self.encoder(x)
    quantized, _, _ = self.quantizer(e)
    o = self.decoder(quantized)
    return o
```

Sources: [net.py:145-161]()

## Encoder Architecture

The `Encoder` class implements the compression pathway, progressively downsampling input audio through a series of `EncoderBlock` layers with increasing stride values. The total downsampling factor is 2 × 4 × 5 × 8 = 320, providing significant compression.

| Layer | Input Channels | Output Channels | Stride | Cumulative Downsampling |
|-------|---------------|-----------------|--------|------------------------|
| Initial Conv | 1 | C | 1 | 1× |
| EncoderBlock 1 | C | 2C | 2 | 2× |
| EncoderBlock 2 | 2C | 4C | 4 | 8× |
| EncoderBlock 3 | 4C | 8C | 5 | 40× |
| EncoderBlock 4 | 8C | 16C | 8 | 320× |
| Final Conv | 16C | D | 1 | 320× |

```mermaid
graph LR
    subgraph "Encoder Pipeline"
        Audio["Audio (1 channel)"] --> Conv1["CausalConv1d<br/>kernel=7<br/>1→C channels"]
        Conv1 --> EB1["EncoderBlock<br/>stride=2<br/>C→2C channels"]
        EB1 --> EB2["EncoderBlock<br/>stride=4<br/>2C→4C channels"]
        EB2 --> EB3["EncoderBlock<br/>stride=5<br/>4C→8C channels"]
        EB3 --> EB4["EncoderBlock<br/>stride=8<br/>8C→16C channels"]
        EB4 --> Conv2["CausalConv1d<br/>kernel=3<br/>16C→D channels"]
        Conv2 --> Latent["Latent Representation"]
    end
    
    subgraph "Downsampling Factors"
        F1["1×"] 
        F2["2×"]
        F3["8×"]
        F4["40×"]
        F5["320×"]
    end
    
    Conv1 -.-> F1
    EB1 -.-> F2
    EB2 -.-> F3
    EB3 -.-> F4
    EB4 -.-> F5
    Conv2 -.-> F5
```

Each `EncoderBlock` contains three `ResidualUnit` layers with dilations [1, 3, 9] followed by a strided `CausalConv1d` for downsampling. The sequential application of ELU activations provides non-linear processing between blocks.

Sources: [net.py:101-121](), [net.py:55-75]()

## Decoder Architecture

The `Decoder` class implements the reconstruction pathway, performing the inverse operations of the encoder. It uses `DecoderBlock` layers with `CausalConvTranspose1d` operations to progressively upsample the quantized latent representation back to the original audio resolution.

```mermaid
graph LR
    subgraph "Decoder Pipeline"
        Latent["Quantized Latent<br/>(D channels)"] --> Conv1["CausalConv1d<br/>kernel=7<br/>D→16C channels"]
        Conv1 --> DB1["DecoderBlock<br/>stride=8<br/>16C→8C channels"]
        DB1 --> DB2["DecoderBlock<br/>stride=5<br/>8C→4C channels"]
        DB2 --> DB3["DecoderBlock<br/>stride=4<br/>4C→2C channels"]
        DB3 --> DB4["DecoderBlock<br/>stride=2<br/>2C→C channels"]
        DB4 --> Conv2["CausalConv1d<br/>kernel=7<br/>C→1 channel"]
        Conv2 --> Audio["Reconstructed Audio"]
    end
    
    subgraph "Upsampling Factors"
        U1["1×"]
        U2["8×"]
        U3["40×"]
        U4["160×"]
        U5["320×"]
    end
    
    Conv1 -.-> U1
    DB1 -.-> U2
    DB2 -.-> U3
    DB3 -.-> U4
    DB4 -.-> U5
    Conv2 -.-> U5
```

The decoder architecture mirrors the encoder with symmetric upsampling ratios. Each `DecoderBlock` begins with `CausalConvTranspose1d` for upsampling, followed by three `ResidualUnit` layers with the same dilation pattern [1, 3, 9].

Sources: [net.py:123-143](), [net.py:77-99]()

## Quantization System

The quantization component uses `ResidualVQ` from the `vector_quantize_pytorch` library, implementing residual vector quantization for discrete latent representation. This component is critical for achieving the discrete, compressible representation required for audio codec applications.

```mermaid
graph TD
    subgraph "ResidualVQ Configuration"
        Input["Continuous Latent<br/>(batch, D, time)"] --> RVQ["ResidualVQ"]
        RVQ --> Quantized["Quantized Latent"]
        RVQ --> Indices["Codebook Indices"]
        RVQ --> Loss["Quantization Loss"]
        
        subgraph "RVQ Parameters"
            NumQ["num_quantizers: n_q"]
            Dim["dim: D"]
            CodebookSize["codebook_size: int"]
            KMeans["kmeans_init: True"]
            KMeansIters["kmeans_iters: 100"]
            EMA["threshold_ema_dead_code: 2"]
        end
        
        RVQ -.-> NumQ
        RVQ -.-> Dim
        RVQ -.-> CodebookSize
        RVQ -.-> KMeans
        RVQ -.-> KMeansIters
        RVQ -.-> EMA
    end
```

The `ResidualVQ` instantiation in [net.py:150-153]() configures the quantizer with:
- `num_quantizers=n_q`: Number of quantization stages
- `dim=D`: Latent dimension matching encoder output
- `codebook_size`: Vocabulary size for each quantizer
- `kmeans_init=True`: K-means initialization for codebook vectors
- `kmeans_iters=100`: Number of K-means iterations during initialization
- `threshold_ema_dead_code=2`: Threshold for dead code detection in EMA updates

Sources: [net.py:150-153]()

## Data Flow and Compression

The complete SoundStream pipeline achieves neural audio compression through the following data transformations:

```mermaid
sequenceDiagram
    participant Input as "Input Audio"
    participant Encoder as "Encoder"
    participant RVQ as "ResidualVQ"
    participant Decoder as "Decoder"
    participant Output as "Reconstructed Audio"
    
    Input->>Encoder: Raw waveform (batch, 1, samples)
    Note over Encoder: 320× downsampling
    Encoder->>RVQ: Continuous latent (batch, D, samples/320)
    Note over RVQ: Discrete quantization
    RVQ->>Decoder: Quantized latent (batch, D, samples/320)
    Note over Decoder: 320× upsampling
    Decoder->>Output: Reconstructed waveform (batch, 1, samples)
    
    Note over Input,Output: Compression ratio: 320×<br/>Plus quantization bit reduction
```

The compression process involves two complementary mechanisms:

1. **Temporal Compression**: The encoder-decoder pair provides 320× temporal compression through progressive downsampling/upsampling
2. **Quantization Compression**: ResidualVQ converts continuous latent values to discrete indices, enabling entropy coding for further compression

The combination of these mechanisms allows SoundStream to achieve high compression ratios while maintaining audio quality through the learned representations.

Sources: [net.py:145-161](), [net.py:156-161]()

---

# Page: Discriminators

# Discriminators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [net.py](net.py)

</details>



## Purpose and Scope

This document covers the dual discriminator system used in the SoundStream neural audio codec for adversarial training. The discriminators analyze both time-domain and frequency-domain representations of audio to guide the generator toward producing realistic audio reconstructions.

The system consists of two complementary discriminators: `WaveDiscriminator` for time-domain analysis and `STFTDiscriminator` for frequency-domain analysis. For information about the generator being trained against these discriminators, see [SoundStream Generator](#3). For details about the training loop that orchestrates the adversarial process, see [Training System](#6).

## Architecture Overview

The discriminator system implements a multi-scale, multi-domain approach to audio discrimination, combining time-domain waveform analysis with frequency-domain spectral analysis.

```mermaid
graph TB
    subgraph "Input Audio Processing"
        AudioReal["Real Audio x"]
        AudioGen["Generated Audio G_x"]
    end
    
    subgraph "Time Domain Analysis"
        WaveDisc["WaveDiscriminator"]
        WaveDisc1["WaveDiscriminatorBlock<br/>Scale 1"]
        WaveDisc2["WaveDiscriminatorBlock<br/>Scale 2"] 
        WaveDisc4["WaveDiscriminatorBlock<br/>Scale 4"]
        AvgPool["AvgPool1d<br/>Downsampling"]
    end
    
    subgraph "Frequency Domain Analysis"
        STFT["STFT Transform"]
        STFTDisc["STFTDiscriminator"]
        ResUnit2D["ResidualUnit2d<br/>Building Blocks"]
    end
    
    subgraph "Output Features"
        WaveFeats["Wave Feature Maps<br/>Multi-scale"]
        STFTFeats["STFT Feature Maps<br/>Spectral"]
    end
    
    AudioReal --> WaveDisc
    AudioGen --> WaveDisc
    AudioReal --> STFT
    AudioGen --> STFT
    
    WaveDisc --> WaveDisc1
    WaveDisc1 --> AvgPool
    AvgPool --> WaveDisc2
    WaveDisc2 --> AvgPool
    AvgPool --> WaveDisc4
    
    STFT --> STFTDisc
    STFTDisc --> ResUnit2D
    
    WaveDisc1 --> WaveFeats
    WaveDisc2 --> WaveFeats
    WaveDisc4 --> WaveFeats
    STFTDisc --> STFTFeats
```

Sources: [net.py:227-252](), [net.py:290-344]()

## WaveDiscriminator - Time Domain Analysis

The `WaveDiscriminator` operates directly on audio waveforms, using multiple scales to capture patterns at different temporal resolutions. It consists of multiple `WaveDiscriminatorBlock` instances operating on progressively downsampled versions of the input audio.

### WaveDiscriminatorBlock Architecture

Each `WaveDiscriminatorBlock` implements a convolutional hierarchy that processes raw audio waveforms through increasingly complex feature representations.

```mermaid
graph TD
    Input["Input Waveform<br/>1 channel"] --> Pad["ReflectionPad1d<br/>padding=7"]
    Pad --> Conv1["WNConv1d<br/>1→16 channels<br/>kernel=15"]
    Conv1 --> LReLU1["LeakyReLU<br/>slope=0.2"]
    
    LReLU1 --> Conv2["WNConv1d<br/>16→64 channels<br/>kernel=41, stride=4<br/>groups=4"]
    Conv2 --> LReLU2["LeakyReLU<br/>slope=0.2"]
    
    LReLU2 --> Conv3["WNConv1d<br/>64→256 channels<br/>kernel=41, stride=4<br/>groups=16"]
    Conv3 --> LReLU3["LeakyReLU<br/>slope=0.2"]
    
    LReLU3 --> Conv4["WNConv1d<br/>256→1024 channels<br/>kernel=41, stride=4<br/>groups=64"]
    Conv4 --> LReLU4["LeakyReLU<br/>slope=0.2"]
    
    LReLU4 --> Conv5["WNConv1d<br/>1024→1024 channels<br/>kernel=41, stride=4<br/>groups=256"]
    Conv5 --> LReLU5["LeakyReLU<br/>slope=0.2"]
    
    LReLU5 --> Conv6["WNConv1d<br/>1024→1024 channels<br/>kernel=5, stride=1"]
    Conv6 --> LReLU6["LeakyReLU<br/>slope=0.2"]
    
    LReLU6 --> ConvFinal["WNConv1d<br/>1024→1 channels<br/>kernel=3, stride=1"]
    
    LReLU1 --> FeatureMap["Feature Maps<br/>for Feature Matching"]
    LReLU2 --> FeatureMap
    LReLU3 --> FeatureMap
    LReLU4 --> FeatureMap
    LReLU5 --> FeatureMap
    LReLU6 --> FeatureMap
    ConvFinal --> FeatureMap
```

Sources: [net.py:169-225]()

### Multi-Scale Processing

The `WaveDiscriminator` creates multiple discriminators operating at different temporal scales by progressively downsampling the input audio.

| Scale | Downsampling Factor | Purpose |
|-------|-------------------|---------|
| 1 | 1x (original) | Fine-grained temporal details |
| 2 | 2x downsampled | Mid-level temporal patterns |
| 4 | 4x downsampled | Coarse temporal structures |

```mermaid
graph LR
    subgraph "Multi-Scale Wave Discrimination"
        Input["Original Audio"]
        
        Input --> Disc1["disc_1<br/>WaveDiscriminatorBlock"]
        Input --> Down1["AvgPool1d<br/>kernel=4, stride=2"]
        Down1 --> Disc2["disc_2<br/>WaveDiscriminatorBlock"]
        Down1 --> Down2["AvgPool1d<br/>kernel=4, stride=2"]
        Down2 --> Disc4["disc_4<br/>WaveDiscriminatorBlock"]
        
        Disc1 --> Features1["Scale 1 Features"]
        Disc2 --> Features2["Scale 2 Features"]
        Disc4 --> Features4["Scale 4 Features"]
    end
```

Sources: [net.py:227-252]()

### Implementation Details

The `WaveDiscriminator` uses several key architectural choices:

- **Weight Normalization**: All convolutions use `weight_norm` via the `WNConv1d` helper function [net.py:165-166]()
- **Grouped Convolutions**: Later layers use grouped convolutions to reduce parameters while maintaining representational capacity [net.py:180-197]()
- **Feature Length Tracking**: The `features_lengths` method calculates output dimensions for each layer to support variable-length inputs [net.py:208-217]()

## STFTDiscriminator - Frequency Domain Analysis

The `STFTDiscriminator` operates on Short-Time Fourier Transform (STFT) representations of audio, analyzing spectral patterns in the frequency-time domain using 2D convolutions.

### ResidualUnit2d Building Blocks

The core building block is `ResidualUnit2d`, which implements residual connections for 2D convolutions with separate stride control for time and frequency dimensions.

```mermaid
graph TD
    Input2D["Input STFT<br/>2D Feature Map"] --> MainPath["Main Processing Path"]
    Input2D --> SkipPath["Skip Connection Path"]
    
    subgraph "Main Processing"
        MainPath --> Conv2D1["Conv2d<br/>kernel=(3,3)<br/>padding=same"]
        Conv2D1 --> ELU1["ELU Activation"]
        ELU1 --> Pad2D["F.pad<br/>[s_t+1,0,s_f+1,0]"]
        Pad2D --> Conv2D2["Conv2d<br/>kernel=(s_f+2,s_t+2)<br/>stride=(s_f,s_t)"]
    end
    
    subgraph "Skip Connection"
        SkipPath --> SkipConv["Conv2d<br/>1x1 kernel<br/>stride=(s_f,s_t)"]
    end
    
    Conv2D2 --> Add["Addition"]
    SkipConv --> Add
    Add --> Output["Output Feature Map"]
```

Sources: [net.py:257-287]()

### STFTDiscriminator Layer Stack

The `STFTDiscriminator` combines multiple `ResidualUnit2d` blocks with varying stride patterns to progressively downsample the frequency-time representation.

| Layer | Input Channels | Output Channels | Time Stride | Frequency Stride | Purpose |
|-------|---------------|----------------|-------------|------------------|---------|
| Initial | 2 | 32 | - | - | STFT preprocessing |
| ResUnit 1 | 32 | 2*C | 1 | 2 | Initial feature extraction |
| ResUnit 2 | 2*C | 4*C | 2 | 2 | Temporal downsampling |
| ResUnit 3 | 4*C | 4*C | 1 | 2 | Frequency downsampling |
| ResUnit 4 | 4*C | 8*C | 2 | 2 | Joint downsampling |
| ResUnit 5 | 8*C | 8*C | 1 | 2 | Frequency focus |
| ResUnit 6 | 8*C | 16*C | 2 | 2 | Final downsampling |
| Output | 16*C | 1 | - | - | Classification head |

```mermaid
graph TD
    STFTInput["STFT Input<br/>2 channels<br/>(real, imaginary)"] --> InitConv["Conv2d<br/>2→32 channels<br/>kernel=(7,7)"]
    InitConv --> InitELU["ELU"]
    
    InitELU --> RU1["ResidualUnit2d<br/>32→2*C<br/>s_t=1, s_f=2"]
    RU1 --> ELU1["ELU"]
    
    ELU1 --> RU2["ResidualUnit2d<br/>2*C→4*C<br/>s_t=2, s_f=2"]
    RU2 --> ELU2["ELU"]
    
    ELU2 --> RU3["ResidualUnit2d<br/>4*C→4*C<br/>s_t=1, s_f=2"]
    RU3 --> ELU3["ELU"]
    
    ELU3 --> RU4["ResidualUnit2d<br/>4*C→8*C<br/>s_t=2, s_f=2"]
    RU4 --> ELU4["ELU"]
    
    ELU4 --> RU5["ResidualUnit2d<br/>8*C→8*C<br/>s_t=1, s_f=2"]
    RU5 --> ELU5["ELU"]
    
    ELU5 --> RU6["ResidualUnit2d<br/>8*C→16*C<br/>s_t=2, s_f=2"]
    RU6 --> ELU6["ELU"]
    
    ELU6 --> FinalConv["Conv2d<br/>16*C→1<br/>kernel=(F_bins//64, 1)"]
```

Sources: [net.py:290-344]()

## Feature Extraction and Integration

Both discriminators return hierarchical feature maps that serve dual purposes in the adversarial training process:

1. **Adversarial Loss**: Final layer outputs provide real/fake classification signals
2. **Feature Matching Loss**: Intermediate layer outputs enable feature matching between real and generated audio

### Feature Map Structure

```mermaid
graph TB
    subgraph "WaveDiscriminator Features"
        WaveInput["Audio Waveform"] --> WaveBlock["WaveDiscriminatorBlock"]
        WaveBlock --> WaveF1["Layer 1 Features<br/>16 channels"]
        WaveBlock --> WaveF2["Layer 2 Features<br/>64 channels"]
        WaveBlock --> WaveF3["Layer 3 Features<br/>256 channels"]
        WaveBlock --> WaveF4["Layer 4 Features<br/>1024 channels"]
        WaveBlock --> WaveF5["Layer 5 Features<br/>1024 channels"]
        WaveBlock --> WaveF6["Layer 6 Features<br/>1024 channels"]
        WaveBlock --> WaveF7["Final Output<br/>1 channel"]
    end
    
    subgraph "STFTDiscriminator Features"
        STFTInput["STFT Spectrogram"] --> STFTBlock["STFTDiscriminator"]
        STFTBlock --> STFTF1["Layer 1 Features<br/>32 channels"]
        STFTBlock --> STFTF2["Layer 2 Features<br/>2*C channels"]
        STFTBlock --> STFTF3["Layer 3 Features<br/>4*C channels"]
        STFTBlock --> STFTF4["Layer 4 Features<br/>4*C channels"]
        STFTBlock --> STFTF5["Layer 5 Features<br/>8*C channels"]
        STFTBlock --> STFTF6["Layer 6 Features<br/>8*C channels"]
        STFTBlock --> STFTF7["Layer 7 Features<br/>16*C channels"]
        STFTBlock --> STFTF8["Final Output<br/>1 channel"]
    end
    
    subgraph "Loss Computation"
        WaveF1 --> FeatureMatch["Feature Matching Loss"]
        WaveF2 --> FeatureMatch
        WaveF3 --> FeatureMatch
        WaveF4 --> FeatureMatch
        WaveF5 --> FeatureMatch
        WaveF6 --> FeatureMatch
        STFTF1 --> FeatureMatch
        STFTF2 --> FeatureMatch
        STFTF3 --> FeatureMatch
        STFTF4 --> FeatureMatch
        STFTF5 --> FeatureMatch
        STFTF6 --> FeatureMatch
        STFTF7 --> FeatureMatch
        
        WaveF7 --> AdvLoss["Adversarial Loss"]
        STFTF8 --> AdvLoss
    end
```

Sources: [net.py:219-224](), [net.py:339-344]()

The discriminator system provides comprehensive analysis of audio quality across multiple scales and domains, enabling the SoundStream generator to produce high-fidelity audio reconstructions through adversarial training.

---

# Page: Building Blocks and Components

# Building Blocks and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [net.py](net.py)

</details>



## Purpose and Scope

This document covers the foundational neural network components and building blocks that form the core architecture of the SoundStream system. These components are the primitive operations and modular units that are composed together to create the complete generator and discriminator networks.

For information about how these components are assembled into the complete SoundStream generator pipeline, see [SoundStream Generator](#3). For details about the discriminator architectures that use these blocks, see [Discriminators](#4). For the overall training system that orchestrates these components, see [Training System](#6).

## Causal Convolution Components

The SoundStream architecture relies heavily on causal convolutions to maintain temporal causality in audio processing. These components ensure that future audio samples do not influence past predictions, which is critical for real-time audio generation.

### CausalConv1d and CausalConvTranspose1d

```mermaid
graph TD
    Input["Input Audio Tensor"] --> Padding["Causal Padding<br/>[causal_padding, 0]"]
    Padding --> Conv["Standard Conv1d<br/>Operation"]
    Conv --> Output["Causal Output"]
    
    subgraph "Padding Calculation"
        KernelSize["kernel_size"] --> PadCalc["causal_padding = <br/>dilation * (kernel_size - 1)"]
        Dilation["dilation"] --> PadCalc
    end
    
    subgraph "Transpose Variant"
        TransInput["Input Tensor"] --> TransConv["ConvTranspose1d<br/>Operation"]
        TransConv --> Trim["Trim causal_padding<br/>from end"]
        Trim --> TransOutput["Causal Transpose Output"]
    end
```

The `CausalConv1d` class extends PyTorch's standard `Conv1d` to implement causal convolution by applying left-padding before the convolution operation. The `CausalConvTranspose1d` applies the same principle in reverse, trimming the output to maintain causality.

**Sources:** [net.py:11-34]()

### Component Implementation Details

| Component | Key Mechanism | Purpose |
|-----------|---------------|---------|
| `CausalConv1d` | Left-padding by `dilation * (kernel_size - 1)` | Ensures no future information leakage |
| `CausalConvTranspose1d` | Post-convolution trimming | Maintains causality in upsampling operations |

## Residual Units

### ResidualUnit for 1D Audio Processing

The `ResidualUnit` implements the core residual connection pattern used throughout the encoder and decoder blocks. It uses dilated causal convolutions with skip connections.

```mermaid
graph LR
    Input["x"] --> Branch1["Identity Path"]
    Input --> Branch2["Processing Path"]
    
    subgraph "Processing Path Details"
        CConv["CausalConv1d<br/>kernel_size=7<br/>dilation=D"] --> ELU["ELU Activation"]
        ELU --> Conv1["Conv1d<br/>kernel_size=1"]
    end
    
    Branch2 --> Conv1
    Branch1 --> Add["Addition (+)"]
    Conv1 --> Add
    Add --> Output["x + processed(x)"]
```

The dilations used in the encoder and decoder blocks follow the pattern `[1, 3, 9]`, providing multi-scale temporal receptive fields within each block.

**Sources:** [net.py:37-52]()

### ResidualUnit2d for STFT Processing

The `ResidualUnit2d` extends the residual concept to 2D convolutions for processing STFT spectrograms in the discriminator.

```mermaid
graph TD
    Input2D["STFT Input<br/>(freq, time)"] --> MainPath["Main Processing Path"]
    Input2D --> SkipPath["Skip Connection Path"]
    
    subgraph "Main Path"
        Conv2D1["Conv2d<br/>kernel_size=(3,3)<br/>padding='same'"] --> ELU2D["ELU"]
        ELU2D --> Conv2D2["Conv2d<br/>kernel_size=(s_f+2, s_t+2)<br/>stride=(s_f, s_t)"]
    end
    
    subgraph "Skip Path"
        SkipConv["Conv2d<br/>kernel_size=(1,1)<br/>stride=(s_f, s_t)"]
    end
    
    MainPath --> Conv2D2
    SkipPath --> SkipConv
    Conv2D2 --> Addition["Addition (+)"]
    SkipConv --> Addition
    Addition --> Output2D["Residual Output"]
```

**Sources:** [net.py:257-287]()

## Encoder and Decoder Building Blocks

### EncoderBlock Architecture

Each `EncoderBlock` combines three `ResidualUnit` components with increasing dilation rates, followed by a downsampling causal convolution.

```mermaid
graph TD
    BlockInput["Input<br/>(out_channels//2)"] --> RU1["ResidualUnit<br/>dilation=1"]
    RU1 --> ELU1["ELU"] --> RU2["ResidualUnit<br/>dilation=3"]
    RU2 --> ELU2["ELU"] --> RU3["ResidualUnit<br/>dilation=9"] 
    RU3 --> ELU3["ELU"] --> DownsampleConv["CausalConv1d<br/>kernel_size=2*stride<br/>stride=stride"]
    DownsampleConv --> BlockOutput["Output<br/>(out_channels)"]
    
    subgraph "Dilation Pattern"
        D1["1"] --> D3["3"] --> D9["9"]
    end
```

The encoder blocks use strides of `[2, 4, 5, 8]` to achieve the total compression ratio of 320x.

**Sources:** [net.py:55-74]()

### DecoderBlock Architecture

The `DecoderBlock` reverses the encoder operation, starting with upsampling followed by three residual units with the same dilation pattern.

```mermaid
graph TD
    DecInput["Input<br/>(2*out_channels)"] --> UpsampleConv["CausalConvTranspose1d<br/>kernel_size=2*stride<br/>stride=stride"]
    UpsampleConv --> DecELU1["ELU"] --> DecRU1["ResidualUnit<br/>dilation=1"]
    DecRU1 --> DecELU2["ELU"] --> DecRU2["ResidualUnit<br/>dilation=3"]
    DecRU2 --> DecELU3["ELU"] --> DecRU3["ResidualUnit<br/>dilation=9"]
    DecRU3 --> DecOutput["Output<br/>(out_channels)"]
```

**Sources:** [net.py:77-98]()

## Discriminator Building Blocks

### WaveDiscriminatorBlock Structure

The `WaveDiscriminatorBlock` implements a multi-layer convolutional discriminator with weight normalization and grouped convolutions for computational efficiency.

```mermaid
graph TD
    WaveInput["Audio Input<br/>(1 channel)"] --> Layer0["ReflectionPad1d + WNConv1d<br/>1→16, kernel=15"]
    Layer0 --> Layer1["WNConv1d + LeakyReLU<br/>16→64, kernel=41, stride=4, groups=4"]
    Layer1 --> Layer2["WNConv1d + LeakyReLU<br/>64→256, kernel=41, stride=4, groups=16"]
    Layer2 --> Layer3["WNConv1d + LeakyReLU<br/>256→1024, kernel=41, stride=4, groups=64"]
    Layer3 --> Layer4["WNConv1d + LeakyReLU<br/>1024→1024, kernel=41, stride=4, groups=256"]
    Layer4 --> Layer5["WNConv1d + LeakyReLU<br/>1024→1024, kernel=5, stride=1"]
    Layer5 --> Final["WNConv1d<br/>1024→1, kernel=3"]
    Final --> DiscOutput["Discriminator Output"]
```

**Sources:** [net.py:169-224]()

### Weight Normalization Wrapper

The `WNConv1d` function applies weight normalization to standard convolution layers, which stabilizes training in the discriminator.

```python
def WNConv1d(*args, **kwargs):
    return weight_norm(nn.Conv1d(*args, **kwargs))
```

**Sources:** [net.py:165-166]()

## Component Composition Architecture

### Building Block Hierarchy

The following diagram shows how the primitive components compose into higher-level architectural units:

```mermaid
graph TB
    subgraph "Primitive Components"
        CausalConv1d --> ResidualUnit
        CausalConvTranspose1d --> DecoderBlock
        WNConv1d --> WaveDiscriminatorBlock
        Conv2d --> ResidualUnit2d
    end
    
    subgraph "Intermediate Blocks"  
        ResidualUnit --> EncoderBlock
        ResidualUnit --> DecoderBlock
        ResidualUnit2d --> STFTDiscriminator
        WaveDiscriminatorBlock --> WaveDiscriminator
    end
    
    subgraph "High-Level Models"
        EncoderBlock --> Encoder
        DecoderBlock --> Decoder
        Encoder --> SoundStream
        Decoder --> SoundStream
        WaveDiscriminator --> TrainingSystem["Training System"]
        STFTDiscriminator --> TrainingSystem
    end
```

**Sources:** [net.py:1-345]()

### Channel Progression Patterns

The encoder and decoder follow systematic channel progression patterns:

| Block Type | Input Channels | Output Channels | Stride | Compression |
|------------|----------------|-----------------|--------|-------------|
| EncoderBlock 1 | C | 2C | 2 | 2x |
| EncoderBlock 2 | 2C | 4C | 4 | 8x |
| EncoderBlock 3 | 4C | 8C | 5 | 40x |
| EncoderBlock 4 | 8C | 16C | 8 | 320x |

The decoder reverses this pattern exactly, with `DecoderBlock` inputs being double the output channels to accommodate skip connections or concatenated features.

**Sources:** [net.py:101-142]()

## Implementation Specifications

### Activation Functions and Normalizations

| Component | Activation | Normalization | Purpose |
|-----------|------------|---------------|---------|
| `ResidualUnit` | ELU | None | Smooth gradients in generator |
| `ResidualUnit2d` | ELU | None | Spectral feature processing |
| `WaveDiscriminatorBlock` | LeakyReLU(0.2) | Weight Norm | Discriminator stability |
| `STFTDiscriminator` | ELU | None | Spectral discrimination |

### Kernel Size and Dilation Patterns

The architecture uses specific kernel sizes optimized for audio processing:
- **Causal convolutions:** kernel_size=7 for initial/final layers, kernel_size=3 for intermediate
- **Residual units:** kernel_size=7 with dilations [1, 3, 9] 
- **Downsampling/upsampling:** kernel_size=2*stride for symmetric operations
- **Discriminators:** Large kernels (15, 41) for broad receptive fields

**Sources:** [net.py:37-324]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [net.py](net.py)

</details>



## Purpose and Scope

This document covers the GAN-based training system that orchestrates the SoundStream neural audio codec training process. The training system is implemented in `main.py` and coordinates the generator-discriminator adversarial training, multi-component loss computation, and optimization strategy.

For information about the SoundStream generator architecture, see [SoundStream Generator](#3). For details about the discriminator architectures, see [Discriminators](#4). For data loading and preprocessing, see [Data Pipeline](#7).

## Training Architecture Overview

The training system implements a multi-discriminator GAN architecture where the `SoundStream` model acts as the generator and is trained adversarially against two discriminators: `WaveDiscriminator` and `STFTDiscriminator`.

### Core Training Components

```mermaid
graph TB
    subgraph "Model Components"
        SoundStream["SoundStream<br/>(Generator)"]
        WaveDiscriminator["WaveDiscriminator<br/>(Time Domain)"]
        STFTDiscriminator["STFTDiscriminator<br/>(Frequency Domain)"]
    end
    
    subgraph "Data Flow"
        NSynthDataset["NSynthDataset"]
        DataLoader["DataLoader<br/>with collate_fn"]
        BatchX["Batch Audio x"]
        BatchGX["Generated Audio G_x"]
    end
    
    subgraph "STFT Processing"
        STFT["torch.stft<br/>n_fft=1024, hop=256"]
        STFTReal["s_x (Real STFT)"]
        STFTFake["s_G_x (Fake STFT)"]
    end
    
    subgraph "Feature Extraction"
        WaveFeatsReal["features_wave_disc_x"]
        WaveFeatsGene["features_wave_disc_G_x"]
        STFTFeatsReal["features_stft_disc_x"]
        STFTFeatsGene["features_stft_disc_G_x"]
    end
    
    subgraph "Loss Computation"
        AdvGLoss["adversarial_g_loss"]
        FeatLoss["feature_loss"] 
        SpecRecLoss["spectral_reconstruction_loss"]
        AdvDLoss["adversarial_d_loss"]
    end
    
    subgraph "Optimization"
        OptimizerG["optimizer_g<br/>Adam lr=1e-4"]
        OptimizerD["optimizer_d<br/>Adam lr=1e-4"]
    end
    
    NSynthDataset --> DataLoader
    DataLoader --> BatchX
    BatchX --> SoundStream
    SoundStream --> BatchGX
    
    BatchX --> STFT
    BatchGX --> STFT
    STFT --> STFTReal
    STFT --> STFTFake
    
    BatchX --> WaveDiscriminator
    BatchGX --> WaveDiscriminator
    STFTReal --> STFTDiscriminator
    STFTFake --> STFTDiscriminator
    
    WaveDiscriminator --> WaveFeatsReal
    WaveDiscriminator --> WaveFeatsGene
    STFTDiscriminator --> STFTFeatsReal
    STFTDiscriminator --> STFTFeatsGene
    
    WaveFeatsGene --> AdvGLoss
    STFTFeatsGene --> AdvGLoss
    WaveFeatsReal --> FeatLoss
    WaveFeatsGene --> FeatLoss
    STFTFeatsReal --> FeatLoss
    STFTFeatsGene --> FeatLoss
    BatchX --> SpecRecLoss
    BatchGX --> SpecRecLoss
    
    WaveFeatsReal --> AdvDLoss
    WaveFeatsGene --> AdvDLoss
    STFTFeatsReal --> AdvDLoss
    STFTFeatsGene --> AdvDLoss
    
    AdvGLoss --> OptimizerG
    FeatLoss --> OptimizerG
    SpecRecLoss --> OptimizerG
    AdvDLoss --> OptimizerD
    
    OptimizerG --> SoundStream
    OptimizerD --> WaveDiscriminator
    OptimizerD --> STFTDiscriminator
```

**Sources:** [main.py:21-28](), [main.py:89-90](), [main.py:116-130]()

### Training Constants and Hyperparameters

The training system uses the following key hyperparameters defined at the module level:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `LAMBDA_ADV` | 1 | Adversarial loss weight |
| `LAMBDA_FEAT` | 100 | Feature matching loss weight |
| `LAMBDA_REC` | 1 | Spectral reconstruction loss weight |
| `N_EPOCHS` | 2 | Number of training epochs |
| `BATCH_SIZE` | 4 | Training batch size |
| Learning Rate | 1e-4 | Adam optimizer learning rate |
| Beta Values | (0.5, 0.9) | Adam optimizer momentum parameters |

**Sources:** [main.py:15-19](), [main.py:89-90]()

## Loss Functions

The training system implements four distinct loss functions that work together to train the generator and discriminators effectively.

### Generator Loss Components

```mermaid
graph TD
    subgraph "Generator Loss Pipeline"
        InputX["Input Audio x"]
        GenAudioGX["Generated Audio G_x"]
        
        subgraph "Adversarial Generator Loss"
            FeatSTFTGX["features_stft_disc_G_x"]
            FeatWaveGX["features_wave_disc_G_x"]
            LengthsSTFT["lengths_stft"]
            LengthsWave["lengths_wave"]
            AdvGLoss["adversarial_g_loss<br/>F.relu(1-features[-1])"]
        end
        
        subgraph "Feature Matching Loss"
            FeatSTFTX["features_stft_disc_x"]
            FeatWaveX["features_wave_disc_x"]
            FeatMatchLoss["feature_loss<br/>L1 distance between features"]
        end
        
        subgraph "Spectral Reconstruction Loss"
            MelSpec["MelSpectrogram<br/>Multiple scales 2^6 to 2^11"]
            SpecLoss["spectral_reconstruction_loss<br/>L1 + Log-spectral distance"]
        end
        
        subgraph "Combined Generator Loss"
            CriterionG["criterion_g<br/>LAMBDA_ADV * adv + LAMBDA_FEAT * feat + LAMBDA_REC * spec"]
        end
    end
    
    InputX --> GenAudioGX
    GenAudioGX --> FeatSTFTGX
    GenAudioGX --> FeatWaveGX
    GenAudioGX --> SpecLoss
    
    FeatSTFTGX --> AdvGLoss
    FeatWaveGX --> AdvGLoss
    LengthsSTFT --> AdvGLoss
    LengthsWave --> AdvGLoss
    
    FeatSTFTX --> FeatMatchLoss
    FeatWaveX --> FeatMatchLoss
    FeatSTFTGX --> FeatMatchLoss
    FeatWaveGX --> FeatMatchLoss
    
    InputX --> MelSpec
    GenAudioGX --> MelSpec
    MelSpec --> SpecLoss
    
    AdvGLoss --> CriterionG
    FeatMatchLoss --> CriterionG
    SpecLoss --> CriterionG
```

**Sources:** [main.py:44-74](), [main.py:92]()

#### Adversarial Generator Loss

The `adversarial_g_loss` function implements the generator's adversarial objective by encouraging the discriminators to classify generated audio as real. It combines outputs from both STFT and wave discriminators using ReLU-based loss computation.

**Sources:** [main.py:44-51]()

#### Feature Matching Loss

The `feature_loss` function computes L1 distance between discriminator features for real and generated audio across all discriminator layers. This helps stabilize training by matching intermediate representations rather than just final outputs.

**Sources:** [main.py:53-60]()

#### Spectral Reconstruction Loss

The `spectral_reconstruction_loss` function operates on multiple mel-spectrogram scales (2^6 to 2^11) and combines L1 distance with log-spectral distance to ensure high-quality audio reconstruction.

**Sources:** [main.py:62-74]()

### Discriminator Loss

The `adversarial_d_loss` function implements the discriminator's training objective by encouraging it to classify real audio as real (score > 1) and generated audio as fake (score < -1) using ReLU-based hinge loss.

**Sources:** [main.py:76-87]()

## Optimization Strategy

The training system uses separate Adam optimizers for generator and discriminator parameters with alternating optimization steps.

### Optimizer Configuration

```mermaid
graph LR
    subgraph "Generator Optimization"
        SoundStreamParams["soundstream.parameters()"]
        OptimizerG["optimizer_g<br/>Adam(lr=1e-4, betas=(0.5, 0.9))"]
        LossG["loss_g<br/>Combined generator loss"]
    end
    
    subgraph "Discriminator Optimization"
        WaveDiscParams["wave_disc.parameters()"]
        STFTDiscParams["stft_disc.parameters()"]
        CombinedParams["list(wave_disc.parameters()) + list(stft_disc.parameters())"]
        OptimizerD["optimizer_d<br/>Adam(lr=1e-4, betas=(0.5, 0.9))"]
        LossD["loss_d<br/>Discriminator loss"]
    end
    
    SoundStreamParams --> OptimizerG
    LossG --> OptimizerG
    
    WaveDiscParams --> CombinedParams
    STFTDiscParams --> CombinedParams
    CombinedParams --> OptimizerD
    LossD --> OptimizerD
```

**Sources:** [main.py:89-90]()

### Training Step Sequence

The training follows a specific sequence within each batch:

1. **Generator Forward Pass**: Compute `G_x = soundstream(x)`
2. **STFT Computation**: Transform both real and generated audio using `torch.stft`
3. **Feature Extraction**: Extract discriminator features for both real and generated samples
4. **Generator Loss**: Compute and backpropagate generator loss
5. **Discriminator Loss**: Compute and backpropagate discriminator loss with detached generated samples

**Sources:** [main.py:116-150]()

## Training Loop Implementation

The training system implements a comprehensive training loop with train/validation/test phases and model checkpointing.

### Training Loop Architecture

```mermaid
sequenceDiagram
    participant Main as "Training Loop"
    participant DataLoader as "train_loader"
    participant SoundStream as "soundstream"
    participant WaveDisc as "wave_disc"  
    participant STFTDisc as "stft_disc"
    participant OptG as "optimizer_g"
    participant OptD as "optimizer_d"
    participant History as "history dict"
    
    loop "for epoch in range(1, N_EPOCHS+1)"
        Note over Main: "Training Phase"
        Main->>Main: "Set models to train mode"
        
        loop "for x, lengths_x in train_loader"
            Main->>SoundStream: "G_x = soundstream(x)"
            Main->>Main: "Compute STFT transforms"
            Main->>WaveDisc: "Extract wave features"
            Main->>STFTDisc: "Extract STFT features"
            Main->>Main: "Compute generator loss"
            Main->>OptG: "optimizer_g.step()"
            Main->>WaveDisc: "Extract wave features (detached)"
            Main->>STFTDisc: "Extract STFT features (detached)"
            Main->>Main: "Compute discriminator loss"
            Main->>OptD: "optimizer_d.step()"
        end
        
        Note over Main: "Validation Phase"
        Main->>Main: "Set models to eval mode"
        loop "for x, lengths_x in valid_loader"
            Main->>Main: "Compute losses without gradients"
        end
        
        Note over Main: "Test Phase"
        loop "for x, lengths_x in test_loader"
            Main->>Main: "Compute losses without gradients"
        end
        
        Main->>History: "Record epoch losses"
        Main->>Main: "Update best_model if improved"
    end
```

**Sources:** [main.py:104-242]()

### Data Processing Pipeline

The training loop includes sophisticated data processing steps:

1. **Batch Loading**: Uses custom `collate_fn` to handle variable-length audio sequences
2. **STFT Computation**: Converts audio to spectrograms using `torch.stft` with Hann window
3. **Length Tracking**: Maintains sequence lengths through discriminator layers for proper loss normalization

**Sources:** [main.py:30-32](), [main.py:118-123]()

### Model Checkpointing

The system implements simple model checkpointing by tracking the best validation generator loss and storing the corresponding model state:

```python
if valid_loss_g < best_val_loss:
    best_model = soundstream.state_dict().copy()
    best_val_loss = valid_loss_g
```

**Sources:** [main.py:95-96](), [main.py:193-195]()

## Training Phases and Evaluation

The training system evaluates models across three distinct phases: training, validation, and test. Each phase follows the same computational pipeline but with different gradient behaviors.

### Phase Configuration

| Phase | Models Mode | Gradient Computation | Loss Storage |
|-------|-------------|---------------------|--------------|
| Training | `train()` | Enabled | `history["train"]` |
| Validation | `eval()` | Disabled (`torch.no_grad()`) | `history["valid"]` |
| Test | `eval()` | Disabled (`torch.no_grad()`) | `history["test"]` |

The `history` dictionary maintains separate tracking for discriminator (`"d"`) and generator (`"g"`) losses across all phases.

**Sources:** [main.py:98-102](), [main.py:106-108](), [main.py:155-157](), [main.py:201-202]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset.py](dataset.py)

</details>



## Purpose and Scope

This document covers the data loading and preprocessing pipeline for the SoundStream neural audio codec. The data pipeline is responsible for loading audio files from the NSynth dataset, converting them into PyTorch tensors, and feeding them efficiently to the training system through batched data loading.

The system implements a simple but effective pipeline using PyTorch's Dataset and DataLoader abstractions. For information about how the loaded data is used in the training process, see [Training System](#6). For details about the neural network models that process the audio data, see [SoundStream Generator](#3).

## NSynthDataset Implementation

The core data loading functionality is implemented in the `NSynthDataset` class, which extends PyTorch's `Dataset` interface to provide audio file loading capabilities specifically for the NSynth dataset format.

### Class Structure and Initialization

The `NSynthDataset` class follows the standard PyTorch Dataset pattern with minimal overhead:

```mermaid
classDiagram
    class NSynthDataset {
        -filenames: List[str]
        -sr: int
        +__init__(audio_dir: str)
        +__len__(): int
        +__getitem__(index: int): Tensor
    }
    
    class Dataset {
        <<abstract>>
        +__len__(): int
        +__getitem__(index: int)
    }
    
    NSynthDataset --|> Dataset
    
    note for NSynthDataset : "Loads .wav files using torchaudio\nStores sample rate from first file\nUses glob for file discovery"
```

The initialization process [dataset.py:9-13]() performs three key operations:

1. **File Discovery**: Uses `glob.glob()` to find all `.wav` files in the specified directory
2. **Sample Rate Detection**: Loads the first audio file to determine the sample rate 
3. **File Path Storage**: Maintains a list of all discovered audio file paths

Sources: [dataset.py:6-13]()

### Data Access Methods

The dataset implements the two required methods for PyTorch Dataset integration:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__len__()` | Returns total number of audio files | Returns length of filenames list |
| `__getitem__(index)` | Loads and returns audio tensor at given index | Uses `torchaudio.load()` to load waveform |

The `__getitem__` method [dataset.py:18-19]() specifically returns only the waveform tensor (first element of the tuple returned by `torchaudio.load()`), discarding the sample rate since it's already stored during initialization.

Sources: [dataset.py:15-19]()

## Data Loading Pipeline

The data pipeline follows a standard PyTorch pattern where the `NSynthDataset` is wrapped by a `DataLoader` for efficient batching and multi-processing support.

### Pipeline Architecture

```mermaid
flowchart TD
    AudioFiles["NSynth Audio Files<br/>(.wav format)"] --> GlobScan["glob.glob()<br/>File Discovery"]
    GlobScan --> FileList["filenames: List[str]"]
    
    FileList --> GetItem["__getitem__(index)<br/>Individual File Access"]
    GetItem --> TorchAudio["torchaudio.load()<br/>Audio Loading"]
    TorchAudio --> Tensor["Audio Tensor<br/>(waveform only)"]
    
    Tensor --> DataLoader["PyTorch DataLoader<br/>Batching & Processing"]
    DataLoader --> TrainingLoop["Training Loop<br/>(main.py)"]
    
    subgraph "NSynthDataset Responsibilities"
        GlobScan
        FileList
        GetItem
        TorchAudio
    end
    
    subgraph "External Components"
        DataLoader
        TrainingLoop
    end
```

Sources: [dataset.py:1-19]()

### Audio File Processing

The pipeline handles audio data with the following characteristics:

- **File Format**: `.wav` files from the NSynth dataset
- **Loading Library**: `torchaudio` for robust audio file I/O
- **Output Format**: PyTorch tensors containing raw waveform data
- **Sample Rate**: Detected from the first file and assumed consistent across all files

The system assumes all audio files in the dataset share the same sample rate, which is typical for curated datasets like NSynth.

Sources: [dataset.py:12-13](), [dataset.py:18-19]()

## Integration with Training System

The data pipeline integrates seamlessly with the broader training architecture through PyTorch's standard data loading mechanisms.

### Data Flow Integration

```mermaid
sequenceDiagram
    participant FS as "File System<br/>(.wav files)"
    participant DS as "NSynthDataset"
    participant DL as "DataLoader"
    participant TL as "Training Loop<br/>(main.py)"
    participant SS as "SoundStream Model"
    
    Note over FS,DS: Dataset Initialization
    DS->>FS: "glob.glob(audio_dir + '/*.wav')"
    FS->>DS: "List of .wav file paths"
    DS->>FS: "Load first file for sample rate"
    FS->>DS: "Sample rate detection"
    
    Note over DS,TL: Training Data Loading
    TL->>DL: "Request batch"
    DL->>DS: "__getitem__(indices)"
    DS->>FS: "torchaudio.load(filename)"
    FS->>DS: "Audio tensor"
    DS->>DL: "Waveform tensors"
    DL->>TL: "Batched audio tensors"
    TL->>SS: "Training batch"
```

The integration relies on PyTorch's `DataLoader` to handle:
- **Batching**: Combining multiple audio files into batched tensors
- **Shuffling**: Randomizing the order of samples across epochs
- **Multi-processing**: Parallel data loading for improved training efficiency
- **Memory Management**: Efficient tensor creation and cleanup

Sources: [dataset.py:1-19]()

## Audio Data Format and Preprocessing

### File Format Requirements

The pipeline expects audio files in the following format:

| Property | Requirement | Implementation |
|----------|-------------|----------------|
| File Extension | `.wav` | Enforced by glob pattern |
| Directory Structure | Flat directory with all files | Single-level glob scan |
| Sample Rate Consistency | All files same rate | Detected from first file |
| Audio Channels | Handled by torchaudio | No explicit channel processing |

### Preprocessing Limitations

The current implementation performs minimal preprocessing:

- **No Normalization**: Audio values returned as-is from `torchaudio.load()`
- **No Duration Validation**: Files of different lengths are allowed
- **No Format Conversion**: Relies on torchaudio's native format support
- **No Metadata Extraction**: Only waveform data is preserved

This minimal preprocessing approach delegates most audio processing responsibilities to the neural network models and training pipeline, keeping the data loading system simple and efficient.

Sources: [dataset.py:12](), [dataset.py:18-19]()

## Performance Considerations

The data pipeline is designed for simplicity rather than optimal performance, with several characteristics that affect training efficiency:

- **Lazy Loading**: Audio files are loaded on-demand during training
- **No Caching**: Each file is loaded from disk every time it's accessed
- **File I/O Dependency**: Training speed limited by disk read performance
- **Memory Efficiency**: Low memory footprint due to on-demand loading

For production deployments or large-scale training, additional optimizations such as pre-loading, caching, or format conversion might be beneficial.

Sources: [dataset.py:18-19]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides guidance for setting up a development environment for the SoundStream neural audio codec implementation. It covers project structure, dependencies, environment configuration, and development workflow. For detailed information about the system architecture, see [Architecture Overview](#2). For training system specifics, see [Training System](#6).

## Project Structure

The SoundStream codebase follows a modular architecture with clear separation between data handling, model definitions, and training orchestration.

### Core File Organization

```mermaid
graph TD
    subgraph "Root Directory"
        main["main.py<br/>Training Orchestration"]
        net["net.py<br/>Model Definitions"]
        dataset["dataset.py<br/>Data Pipeline"]
        readme["README.md<br/>Project Documentation"]
        gitignore[".gitignore<br/>Version Control Config"]
    end
    
    subgraph "Data Directory (Ignored)"
        nsynth["data/nsynth**<br/>NSynth Dataset Files"]
    end
    
    subgraph "Generated Files (Ignored)"
        pycache["__pycache__<br/>Python Bytecode"]
        jupyter[".ipynb_checkpoints<br/>Jupyter Notebooks"]
    end
    
    subgraph "External Assets"
        images["images/<br/>Documentation Assets"]
        soundstream_png["soundstream.png<br/>Architecture Diagram"]
    end
    
    main --> net
    main --> dataset
    dataset --> nsynth
    images --> soundstream_png
```

**Sources:** [.gitignore:1-3](), [README.md:1-29]()

### Component Relationships

```mermaid
graph LR
    subgraph "Development Workflow"
        setup["Environment Setup"]
        data_prep["Data Preparation"]
        model_dev["Model Development"]
        training["Training Execution"]
        validation["Validation & Testing"]
    end
    
    subgraph "File Dependencies"
        setup --> requirements["requirements.txt<br/>(implied)"]
        data_prep --> dataset_py["dataset.py<br/>NSynthDataset"]
        model_dev --> net_py["net.py<br/>SoundStream, Discriminators"]
        training --> main_py["main.py<br/>Training Loop"]
        validation --> main_py
    end
    
    subgraph "External Dependencies"
        torch["PyTorch<br/>Deep Learning Framework"]
        torchaudio["torchaudio<br/>Audio I/O"]
        vq_pytorch["vector-quantize-pytorch<br/>ResidualVQ Implementation"]
    end
    
    dataset_py --> torch
    dataset_py --> torchaudio
    net_py --> torch
    net_py --> vq_pytorch
    main_py --> torch
```

**Sources:** [README.md:9]()

## Dependencies

The project relies on several key external libraries that must be installed for development.

### Core Dependencies

| Component | Library | Purpose | Usage Location |
|-----------|---------|---------|----------------|
| Deep Learning Framework | `torch` | Neural network operations | `net.py`, `main.py`, `dataset.py` |
| Audio Processing | `torchaudio` | Audio file I/O and transforms | `dataset.py` |
| Vector Quantization | `vector-quantize-pytorch` | ResidualVQ implementation | `net.py` |

### Development Dependencies

| Component | Library | Purpose |
|-----------|---------|---------|
| Data Science | `numpy` | Numerical operations |
| Plotting | `matplotlib` | Visualization |
| Progress Tracking | `tqdm` | Training progress bars |

**Sources:** [README.md:9]()

## Environment Setup

### Installation Process

```mermaid
flowchart TD
    start["Start Development Setup"]
    
    subgraph "Python Environment"
        python_check["Verify Python 3.8+"]
        venv_create["Create Virtual Environment<br/>python -m venv soundstream_env"]
        venv_activate["Activate Environment<br/>source soundstream_env/bin/activate"]
    end
    
    subgraph "Dependency Installation"
        torch_install["Install PyTorch<br/>pip install torch torchaudio"]
        vq_install["Install vector-quantize-pytorch<br/>pip install vector-quantize-pytorch"]
        utils_install["Install Utilities<br/>pip install numpy matplotlib tqdm"]
    end
    
    subgraph "Repository Setup"
        clone_repo["Clone Repository<br/>git clone [repo-url]"]
        verify_structure["Verify File Structure<br/>main.py, net.py, dataset.py"]
    end
    
    start --> python_check
    python_check --> venv_create
    venv_create --> venv_activate
    venv_activate --> torch_install
    torch_install --> vq_install
    vq_install --> utils_install
    utils_install --> clone_repo
    clone_repo --> verify_structure
```

**Sources:** [README.md:9]()

## Data Setup

### NSynth Dataset Configuration

The project uses the NSynth dataset for training and evaluation. The data directory structure is configured to be ignored by version control.

```mermaid
graph TD
    subgraph "Data Directory Structure"
        data_root["data/<br/>Root Data Directory"]
        nsynth_dir["data/nsynth**<br/>NSynth Dataset Files"]
        
        subgraph "NSynth Organization"
            train_data["data/nsynth/train/<br/>Training Audio Files"]
            valid_data["data/nsynth/valid/<br/>Validation Audio Files"]
            test_data["data/nsynth/test/<br/>Test Audio Files"]
        end
    end
    
    subgraph "Dataset Loading Pipeline"
        nsynth_dataset["NSynthDataset Class<br/>dataset.py"]
        file_discovery["Audio File Discovery<br/>.wav files"]
        data_loader["PyTorch DataLoader<br/>Batching & Preprocessing"]
    end
    
    data_root --> nsynth_dir
    nsynth_dir --> train_data
    nsynth_dir --> valid_data
    nsynth_dir --> test_data
    
    train_data --> nsynth_dataset
    valid_data --> nsynth_dataset
    test_data --> nsynth_dataset
    
    nsynth_dataset --> file_discovery
    file_discovery --> data_loader
```

**Sources:** [.gitignore:1]()

### Data Preparation Steps

1. **Download NSynth Dataset**: Obtain the NSynth dataset from the official source
2. **Extract to Data Directory**: Place files in `data/nsynth/` structure
3. **Verify File Structure**: Ensure `.wav` files are accessible to `NSynthDataset`
4. **Test Data Loading**: Verify `dataset.py` can discover and load audio files

## Development Workflow

### Code Development Cycle

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Files as "Source Files"
    participant Models as "net.py Models"
    participant Training as "main.py Training"
    participant Data as "dataset.py Pipeline"
    
    Note over Dev,Data: Initial Setup Phase
    Dev->>Files: Edit model architectures
    Files->>Models: Update SoundStream, Discriminators
    
    Note over Dev,Data: Development Iteration
    Dev->>Models: Modify network components
    Models->>Training: Test model integration
    Training->>Data: Verify data compatibility
    Data->>Dev: Report loading issues
    
    Note over Dev,Data: Training Phase  
    Dev->>Training: Execute training script
    Training->>Models: Initialize model weights
    Training->>Data: Load batched audio samples
    Data->>Training: Return preprocessed data
    Training->>Dev: Report training metrics
    
    Note over Dev,Data: Validation Phase
    Dev->>Training: Run validation
    Training->>Models: Forward pass evaluation
    Models->>Dev: Return reconstruction quality
```

**Sources:** [README.md:1-29]()

### File Modification Guidelines

| File | Primary Purpose | Development Focus |
|------|-----------------|-------------------|
| `net.py` | Model architecture definitions | Network component modifications |
| `main.py` | Training orchestration | Loss functions, training loops |
| `dataset.py` | Data pipeline implementation | Data loading, preprocessing |
| `.gitignore` | Version control configuration | Exclude data and cache files |

### Missing Features Development

The implementation has identified missing features from the original SoundStream paper that present development opportunities:

1. **Denoising Capability**: No conditioning signal or Feature-wise Linear Modulation blocks
2. **Bitrate Scalability**: Quantizer dropout not implemented

**Sources:** [README.md:13-16]()

## Version Control Configuration

The project uses Git with specific ignore patterns to exclude large data files and generated content.

### Ignored Patterns

- `data/nsynth**`: NSynth dataset files (large audio data)
- `__pycache__`: Python bytecode cache
- `.ipynb_checkpoints`: Jupyter notebook checkpoints

**Sources:** [.gitignore:1-3]()