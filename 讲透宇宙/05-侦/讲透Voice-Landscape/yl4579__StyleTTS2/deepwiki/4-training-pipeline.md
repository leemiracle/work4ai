<!-- source: DeepWiki mcp.deepwiki.com · repo yl4579/StyleTTS2 · page 4 Training Pipeline · fetched 2026-12-09 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configs/config.yml](Configs/config.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed explanation of the StyleTTS 2 training pipeline. The training process consists of two main stages followed by optional fine-tuning for speaker adaptation. This page covers the training workflow, configuration, and common issues encountered during training.

For information about system architecture, see [System Architecture](#3), and for inference procedures, see [Inference](#5).

## Training Overview

StyleTTS 2 employs a two-stage training approach followed by an optional fine-tuning step:

```mermaid
flowchart LR
    subgraph "First Stage"
        F1["Core Component Training"]
        F2["Monotonic Alignment"]
    end
    
    subgraph "Second Stage"
        S1["Style Diffusion Training"]
        S2["SLM Adversarial Training"]
    end
    
    subgraph "Optional"
        O1["Speaker Adaptation"]
    end
    
    F1 --> F2
    F2 --> S1
    S1 --> S2
    S2 --> O1
```

The pipeline integrates multiple loss components to train different aspects of the model, with certain training phases activated at specific epochs to ensure stable convergence.

Sources: [README.md:45-57](), [Configs/config.yml:6-7]()

## Data Preparation

Before training, data must be structured in a specific format to be compatible with the StyleTTS 2 training scripts.

### Data Format

```
filename.wav|transcription|speaker
```

Each line in the training and validation data files must follow this format, with fields separated by the pipe character (|).

### Data Configuration

The data configuration in the YAML file specifies paths to training and validation data, along with other important parameters:

```yaml
data_params:
  train_data: "Data/train_list.txt"
  val_data: "Data/val_list.txt"
  root_path: "/path/to/wavs"
  OOD_data: "Data/OOD_texts.txt"
  min_length: 50
```

The `OOD_data` parameter is particularly important for the second stage training, as it provides out-of-distribution texts for SLM adversarial training.

Sources: [README.md:56-57](), [Configs/config.yml:19-24]()

## First Stage Training

The first stage focuses on training the core components of the model, including the text encoder, duration predictor, and speech decoder.

```mermaid
flowchart TD
    A["Text Input"] --> B["Text Encoding"]
    B --> C["Duration Prediction"]
    C --> D["Speech Decoder"]
    D --> E["Mel-Spectrogram"]
    
    F["Ground Truth Mel"] --> G["Mel Loss"]
    E --> G
    
    H["TMA Loss"] --> I["Training Objectives"]
    G --> I
    J["Sequence-to-Sequence Loss"] --> I
```

### Command

```bash
accelerate launch train_first.py --config_path ./Configs/config.yml
```

### Key Components

- **Text Encoder**: Processes phonemes into embeddings
- **Duration Predictor**: Predicts the duration of each phoneme
- **Speech Decoder**: Generates mel-spectrograms from encoded text and durations

### Training Phases

1. **Initial Training**: The model learns basic mappings between text and speech
2. **TMA (Text-Mel Aligner)**: Activated at epoch specified by `TMA_epoch` (default: 50), this phase introduces monotonic alignment between text and speech

### Key Loss Components

- `lambda_mel`: Mel-spectrogram reconstruction loss weight (default: 5.0)
- `lambda_mono`: Monotonic alignment loss weight (default: 1.0)
- `lambda_s2s`: Sequence-to-sequence loss weight (default: 1.0)

Sources: [README.md:45-47](), [Configs/config.yml:89-91]()

## Second Stage Training

The second stage enhances the model through style diffusion and adversarial training with Speech Language Models (SLMs).

```mermaid
flowchart TD
    A["First Stage Model"] --> B["Style Diffusion Training"]
    B --> C["SLM Adversarial Training"]
    
    D["Style Encoder"] --> B
    E["WavLM Discriminator"] --> C
    
    F["PLBERT"] --> G["Text Understanding"]
    G --> B
    
    subgraph "Key Loss Components"
        L1["F0 Loss"]
        L2["Norm Loss"]
        L3["Duration Loss"]
        L4["Style Loss"]
        L5["Diffusion Loss"]
        L6["SLM Loss"]
    end
```

### Command

```bash
python train_second.py --config_path ./Configs/config.yml
```

### Training Phases

1. **Style Diffusion**: Activated at epoch specified by `diff_epoch` (default: 20), this phase trains the style diffusion model
2. **Joint Training**: Activated at epoch specified by `joint_epoch` (default: 50), this phase introduces SLM adversarial training

### Key Components

- **Style Diffusion Model**: Generates appropriate style embeddings for input text
- **SLM Discriminator**: Based on WavLM, provides feedback on speech naturalness
- **Differentiable Duration Modeling**: Enables end-to-end training

### Key Loss Components

- `lambda_F0`: F0 reconstruction loss weight (default: 1.0)
- `lambda_norm`: Norm reconstruction loss weight (default: 1.0)
- `lambda_dur`: Duration loss weight (default: 1.0)
- `lambda_ce`: Duration predictor CE loss weight (default: 20.0)
- `lambda_sty`: Style reconstruction loss weight (default: 1.0)
- `lambda_diff`: Score matching loss weight (default: 1.0)
- `lambda_gen`: Generator loss weight (default: 1.0)
- `lambda_slm`: SLM feature matching loss weight (default: 1.0)

Sources: [README.md:48-54](), [Configs/config.yml:93-102](), [Configs/config.yml:85-88]()

## Fine-tuning

Fine-tuning adapts a pre-trained StyleTTS 2 model to new speakers with limited data.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Speaker Adaptation"]
    C["Target Speaker Data"] --> B
    B --> D["Fine-tuned Model"]
    
    subgraph "Fine-tuning Process"
        FT1["Update Style Encoder"]
        FT2["Adapt Speech Decoder"]
        FT3["Optional SLM Training"]
    end
    
    B --> FT1
    B --> FT2
    B --> FT3
```

### Command

```bash
python train_finetune.py --config_path ./Configs/config_ft.yml
```

For single GPU with accelerate:

```bash
accelerate launch --mixed_precision=fp16 --num_processes=1 train_finetune_accelerate.py --config_path ./Configs/config_ft.yml
```

### Fine-tuning Configuration

Fine-tuning uses a separate configuration file (`config_ft.yml`) with different learning rates and fewer epochs. Typically, fine-tuning requires around 1 hour of speech data (approximately 1,000 samples) and takes significantly less time than training from scratch.

Sources: [README.md:77-88]()

## Configuration System

The configuration system uses YAML files to specify all training parameters. The main configuration sections include:

### Model Parameters

```yaml
model_params:
  multispeaker: false
  dim_in: 64 
  hidden_dim: 512
  max_conv_dim: 512
  n_layer: 3
  n_mels: 80
  n_token: 178
  max_dur: 50
  style_dim: 128
  dropout: 0.2
```

### SLM Adversarial Training Parameters

```yaml
slmadv_params:
  min_len: 400
  max_len: 500
  batch_percentage: 0.5
  iter: 10
  thresh: 5
  scale: 0.01
  sig: 1.5
```

The `batch_percentage` parameter is particularly important to prevent out-of-memory issues during SLM adversarial training.

Sources: [Configs/config.yml:33-46](), [Configs/config.yml:108-116]()

## Training Data Flow

The following diagram illustrates the data flow during the training process:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        D1["Text/Audio Data"] --> D2["Phonemization"]
        D2 --> D3["Feature Extraction"]
        D3 --> D4["Training Batches"]
    end
    
    subgraph "First Stage"
        F1["Text Encoder"] --> F2["Duration Predictor"]
        F2 --> F3["Speech Decoder"]
        F3 --> F4["Mel Output"]
        
        F5["Ground Truth Mel"] --> F6["Mel Loss"]
        F4 --> F6
        F6 --> F7["Model Update"]
    end
    
    subgraph "Second Stage"
        S1["PLBERT Encoder"] --> S2["Style Diffusion"]
        S2 --> S3["Speech Decoder"]
        S3 --> S4["Audio Output"]
        
        S5["WavLM Discriminator"] --> S6["Adversarial Loss"]
        S4 --> S6
        S6 --> S7["Model Update"]
    end
    
    D4 --> F1
    D4 --> F5
    F7 --> S1
    D4 --> S5
```

This pipeline integrates multiple components trained with different objectives at different stages, ensuring that all aspects of speech synthesis are properly learned.

Sources: [README.md:45-54](), [Configs/config.yml:85-102]()

## Checkpoint Management

StyleTTS 2 saves checkpoints at regular intervals during training:

- First stage checkpoints: `epoch_1st_XXXXX.pth`
- Second stage checkpoints: `epoch_2nd_XXXXX.pth`

The saving frequency is controlled by the `save_freq` parameter in the configuration file.

For fine-tuning, the model loads the pre-trained weights and continues training from there.

Sources: [README.md:54](), [Configs/config.yml:3]()

## Common Training Issues

### Loss Becomes NaN

- **First Stage**: Avoid mixed precision and ensure batch size is greater than 16
- **Second Stage**: Experiment with different batch sizes (16 is recommended)

### Out of Memory

- Reduce `batch_size` or `max_len` in the configuration file
- For SLM adversarial training, adjust `batch_percentage` to use a smaller portion of the batch

### Non-English Datasets

- Use a pre-trained PL-BERT model for the target language
- The pre-trained [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) supports 14 languages

### SLM Adversarial Training Memory Issues

- If you encounter memory issues after `joint_epoch`, you can skip SLM adversarial training by setting `joint_epoch` larger than `epochs_2nd`

Sources: [README.md:72-74](), [README.md:93-94]()

## Required Pre-trained Models

StyleTTS 2 requires several pre-trained models:

| Module | Purpose | Path |
|--------|---------|------|
| ASR | Text aligner | Utils/ASR/epoch_00080.pth |
| JDC | Pitch extractor | Utils/JDC/bst.t7 |
| PL-BERT | Language representation | Utils/PLBERT/ |

These pre-trained models provide important foundation capabilities for the training process. The ASR model was pre-trained on English, Japanese, and Chinese corpus, while the JDC pitch extractor was pre-trained on English data but works for other languages as well.

Sources: [README.md:66-70](), [Configs/config.yml:14-17]()

## Integration with Inference Pipeline

Once training is complete, the model can be used for inference. The inference pipeline uses the trained components to generate speech from text input:

```mermaid
flowchart LR
    A["Text Input"] --> B["Text Processing"]
    B --> C["Style Generation"]
    C --> D["Duration Prediction"]
    D --> E["Speech Decoder"]
    E --> F["Audio Output"]
    
    G["Reference Audio"] -.-> C
```

The inference pipeline can be used in both single-speaker and multi-speaker modes, depending on the model training configuration.

Sources: [README.md:95-104]()

---

