<!-- source: DeepWiki mcp.deepwiki.com · repo jik876/hifi-gan · page 4 Training Process · fetched 2026-12-09 -->

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This page documents the training process for HiFi-GAN, a generative adversarial network designed for high-fidelity speech synthesis. The training procedure implements the adversarial learning approach that enables the generator to produce realistic audio waveforms from mel-spectrograms. For information about data preparation, see [Data Processing](#3), and for inference, see [Inference](#5).

## Overview

The HiFi-GAN training process follows a standard GAN training pattern with specialized components for audio generation. The system alternates between training the discriminators to distinguish real from generated audio and training the generator to produce audio that can fool the discriminators while maintaining fidelity to the input mel-spectrogram.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        config["Configuration Loading"]
        setup["Model & Optimizer Setup"]
        data["Dataset Preparation"]
        train["Training Loop"]
        valid["Validation"]
        checkpoint["Checkpointing"]
    end
    
    config --> setup
    setup --> data
    data --> train
    train --> valid
    valid --> train
    valid --> checkpoint
    checkpoint --> train
```

Sources: [train.py:228-267]()

## Training Components

The HiFi-GAN training process involves three main model components and several specialized loss functions:

```mermaid
flowchart TD
    subgraph "Model Components"
        g["Generator"] 
        mpd["MultiPeriodDiscriminator"]
        msd["MultiScaleDiscriminator"]
    end
    
    subgraph "Loss Functions"
        adv["Adversarial Loss"]
        mel["Mel-Spectrogram Loss"]
        feat["Feature Matching Loss"]
    end
    
    mel_input["Mel-Spectrogram"] --> g
    g --> audio["Generated Audio"]
    audio --> mpd
    audio --> msd
    real["Real Audio"] --> mpd
    real --> msd
    
    mpd --> adv
    msd --> adv
    audio --> mel_calc["Mel Calculation"]
    mel_calc --> mel
    
    mpd --> feat
    msd --> feat
    
    adv --> total["Total Loss"]
    mel --> total
    feat --> total
    
    total --> g
```

Sources: [train.py:32-35](), [train.py:142-156]()

## Configuration and Setup

Before training begins, HiFi-GAN loads configuration parameters from JSON files, sets up models, optimizers, and data loaders.

### Configuration Files

HiFi-GAN supports three different generator architectures (V1, V2, V3) with corresponding configuration files:

| Config File | Generator Type | Description |
|-------------|---------------|-------------|
| config_v1.json | V1 | Full model with highest quality |
| config_v2.json | V2 | Medium size model |
| config_v3.json | V3 | Lightweight model |

Sources: [README.md:35-37]()

### Model Initialization

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Train as "train()"
    participant Generator as "Generator(h)"
    participant MPD as "MultiPeriodDiscriminator()"
    participant MSD as "MultiScaleDiscriminator()"
    
    Main->>Main: "Parse arguments"
    Main->>Main: "Load JSON config"
    Main->>Train: "Call train() function"
    Train->>Generator: "Initialize generator"
    Train->>MPD: "Initialize MPD"
    Train->>MSD: "Initialize MSD"
    Train->>Train: "Setup optimizers"
    Train->>Train: "Load checkpoints (if exists)"
    Train->>Train: "Prepare datasets"
    Train->>Train: "Enter training loop"
```

Sources: [train.py:32-35](), [train.py:227-267]()

The training initialization code:
1. Parses command-line arguments and loads the configuration file
2. Initializes the Generator, MultiPeriodDiscriminator, and MultiScaleDiscriminator
3. Sets up AdamW optimizers for both generator and discriminators
4. Loads checkpoints if continuing from previous training
5. Sets up learning rate schedulers
6. Prepares training and validation datasets

Sources: [train.py:24-101]()

## Training Loop

The main training loop alternates between updating the discriminators and the generator to maintain balance in the adversarial training process.

```mermaid
flowchart TD
    subgraph "Main Training Loop"
        direction LR
        epoch["For each epoch"]
        batch["For each batch"]
        discrim["Update Discriminators"]
        gen["Update Generator"]
        log["Log & Checkpoint"]
        validate["Validate (periodic)"]
    end
    
    epoch --> batch
    batch --> discrim
    discrim --> gen
    gen --> log
    log --> validate
    validate --> batch
```

Sources: [train.py:105-224]()

### Discriminator Training Step

The discriminator training step:
1. Generates audio from input mel-spectrograms using the current generator
2. Computes discriminator outputs for both real and generated audio
3. Calculates discriminator losses
4. Updates discriminator weights

```mermaid
flowchart LR
    x["Input Mel"] --> g["Generator (detached)"]
    g --> y_g_hat["Generated Audio"]
    y["Real Audio"] --> mpd["MPD"]
    y_g_hat --> mpd
    y --> msd["MSD"]
    y_g_hat --> msd
    mpd --> disc_f["Discriminator F Loss"]
    msd --> disc_s["Discriminator S Loss"]
    disc_f --> disc_all["Total Disc Loss"]
    disc_s --> disc_all
    disc_all --> backward["backward()"]
    backward --> optim["optim_d.step()"]
```

Sources: [train.py:116-139]()

### Generator Training Step

The generator training step:
1. Generates audio from input mel-spectrograms
2. Computes mel-spectrogram from generated audio
3. Calculates mel-spectrogram loss against ground truth
4. Computes discriminator outputs and feature maps for both real and generated audio
5. Calculates feature matching and adversarial losses
6. Updates generator weights

```mermaid
flowchart LR
    x["Input Mel"] --> g["Generator"]
    g --> y_g_hat["Generated Audio"]
    y_g_hat --> y_g_hat_mel["Generated Mel"]
    y_mel["Ground Truth Mel"] --> mel_loss["Mel L1 Loss"]
    y_g_hat_mel --> mel_loss
    
    y["Real Audio"] --> mpd["MPD"]
    y_g_hat --> mpd
    y --> msd["MSD"]
    y_g_hat --> msd
    
    mpd --> fm_f["Feature Matching Loss F"]
    msd --> fm_s["Feature Matching Loss S"]
    mpd --> gen_f["Generator Adversarial Loss F"]
    msd --> gen_s["Generator Adversarial Loss S"]
    
    mel_loss --> gen_all["Total Generator Loss"]
    fm_f --> gen_all
    fm_s --> gen_all
    gen_f --> gen_all
    gen_s --> gen_all
    
    gen_all --> backward["backward()"]
    backward --> optim["optim_g.step()"]
```

Sources: [train.py:142-156]()

## Monitoring and Evaluation

HiFi-GAN incorporates several mechanisms for monitoring training progress and evaluating model quality:

### Tensorboard Logging

The training code logs the following metrics to Tensorboard:
- Generator total loss
- Mel-spectrogram error
- Audio samples (ground truth and generated)
- Spectrograms (input and generated)

Sources: [train.py:182-185](), [train.py:203-211]()

### Validation

At regular intervals, the model performs validation on a separate validation dataset:
1. Temporarily switches the generator to evaluation mode
2. Computes mel-spectrogram error on validation samples
3. Logs validation metrics to Tensorboard
4. Returns the generator to training mode

```mermaid
flowchart TD
    subgraph "Validation Process"
        eval["Set generator.eval()"]
        loop["For each validation batch"]
        infer["Generate audio"]
        mel["Compute mel-spectrogram"]
        error["Calculate L1 loss"]
        log["Log to Tensorboard"]
        train["Set generator.train()"]
    end
    
    eval --> loop
    loop --> infer
    infer --> mel
    mel --> error
    error --> log
    log --> train
```

Sources: [train.py:186-216]()

### Checkpointing

The system saves checkpoints at regular intervals to allow for training continuation and model deployment:
- Generator-only checkpoints (for inference)
- Full checkpoints with discriminators and optimizer states (for training continuation)

Sources: [train.py:168-179]()

## Distributed Training

HiFi-GAN supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel:

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        args["Parse arguments"]
        config["Load config"]
        check["Check GPU count"]
        spawn["mp.spawn() if multiple GPUs"]
        init["Initialize process group"]
        device["Set device for rank"]
        wrap["Wrap models with DistributedDataParallel"]
        sampler["Create DistributedSampler"]
        train["Begin training"]
    end
    
    args --> config
    config --> check
    check --> spawn
    spawn --> init
    init --> device
    device --> wrap
    wrap --> sampler
    sampler --> train
```

Sources: [train.py:25-27](), [train.py:58-61](), [train.py:81-87](), [train.py:264-267]()

Key considerations for distributed training:
1. Batch size is divided by the number of GPUs
2. Each process works on a different subset of the data using DistributedSampler
3. Only the rank 0 process performs validation and saves checkpoints

Sources: [train.py:257-266]()

## Fine-tuning Support

HiFi-GAN provides support for fine-tuning pre-trained models on new datasets, particularly for adapting to mel-spectrograms from other systems like Tacotron2:

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        tacotron["Tacotron2 or other TTS system"]
        mel["Generated mel-spectrograms"]
        dataset["ft_dataset directory"]
        train["train.py with --fine_tuning True"]
        load["Load pre-trained checkpoint"]
        finetune["Fine-tune model"]
        save["Save adapted model"]
    end
    
    tacotron --> mel
    mel --> dataset
    dataset --> train
    train --> load
    load --> finetune
    finetune --> save
```

Sources: [README.md:64-77](), [train.py:244]()

## Command-Line Interface

The training process is controlled through command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| --group_name | Optional group name for experiments | None |
| --input_wavs_dir | Directory containing WAV files | LJSpeech-1.1/wavs |
| --input_mels_dir | Directory for mel-spectrograms (for fine-tuning) | ft_dataset |
| --input_training_file | Training file list | LJSpeech-1.1/training.txt |
| --input_validation_file | Validation file list | LJSpeech-1.1/validation.txt |
| --checkpoint_path | Directory for checkpoint saving | cp_hifigan |
| --config | Configuration file path | (Required) |
| --training_epochs | Number of training epochs | 3100 |
| --stdout_interval | Interval for console logging | 5 batches |
| --checkpoint_interval | Interval for saving checkpoints | 5000 steps |
| --summary_interval | Interval for Tensorboard logging | 100 steps |
| --validation_interval | Interval for validation | 1000 steps |
| --fine_tuning | Enable fine-tuning mode | False |

Sources: [train.py:230-246]()

## Running the Training

To start training HiFi-GAN, use the following command:

```
python train.py --config config_v1.json
```

For fine-tuning on a pre-existing mel-spectrogram dataset:

```
python train.py --fine_tuning True --config config_v1.json
```

Sources: [README.md:34-36](), [README.md:74-76]()

---

