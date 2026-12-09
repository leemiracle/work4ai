<!-- source: DeepWiki mcp.deepwiki.com · repo gemelo-ai/vocos · page 4 Training Pipeline · fetched 2026-12-09 -->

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

