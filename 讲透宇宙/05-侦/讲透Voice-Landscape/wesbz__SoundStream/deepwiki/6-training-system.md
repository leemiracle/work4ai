<!-- source: DeepWiki mcp.deepwiki.com · repo wesbz/SoundStream · page 6 Training System · fetched 2026-12-09 -->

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

