<!-- source: DeepWiki mcp.deepwiki.com · repo shivammehta25/Matcha-TTS · page 4 Training · fetched 2026-12-09 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/model/matcha.yaml](configs/model/matcha.yaml)
- [matcha/models/baselightningmodule.py](matcha/models/baselightningmodule.py)

</details>



This document provides a comprehensive guide on how to train your own Matcha-TTS models. Matcha-TTS uses PyTorch Lightning for training, along with Hydra for configuration management. This page will walk you through the entire training process, from data preparation to advanced training scenarios. For information about data preparation specifically, see [Data Preparation](#4.1).

## Training Overview

Training a Matcha-TTS model involves several key components working together: the dataset module, model architecture, training configuration, and the PyTorch Lightning trainer. The system follows a standardized workflow that makes it easy to experiment with different configurations and datasets.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        direction TB
        DataPrep["Data Preparation"]
        DataStats["Compute Data Statistics"]
        TrainConfig["Configure Training"]
        Train["Run Training"]
        Checkpoint["Save Checkpoints"]
        Eval["Evaluate Model"]
        
        DataPrep --> DataStats
        DataStats --> TrainConfig
        TrainConfig --> Train
        Train --> Checkpoint
        Checkpoint --> Eval
        Eval --> Train
    end
```

Sources: [README.md:117-190]()

## Prerequisites

Before training a Matcha-TTS model, ensure you have:

1. Installed Matcha-TTS from source
   ```bash
   git clone https://github.com/shivammehta25/Matcha-TTS.git
   cd Matcha-TTS
   pip install -e .
   ```

2. A compatible dataset (e.g., LJSpeech or VCTK)
3. Sufficient computational resources (GPU recommended)

## Training Configuration System

Matcha-TTS uses Hydra for configuration management, organizing settings in a hierarchical structure. This makes it easy to modify specific aspects of training without changing code.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        direction TB
        Root["experiment configs"]
        Model["model configs"]
        DataConfig["data configs"]
        OptConfig["optimizer configs"]
        EncoderConfig["encoder configs"]
        DecoderConfig["decoder configs"]
        CFMConfig["cfm configs"]
        SchedulerConfig["scheduler configs"]
        TrainerConfig["trainer configs"]
        
        Root --> Model
        Root --> DataConfig
        Root --> TrainerConfig
        Model --> EncoderConfig
        Model --> DecoderConfig
        Model --> CFMConfig
        Model --> OptConfig
        OptConfig --> SchedulerConfig
    end
```

Key configuration files include:
- `configs/experiment/` - Top-level experiment configurations
- `configs/model/` - Model architecture configurations
- `configs/data/` - Dataset configurations
- `configs/trainer/` - PyTorch Lightning trainer configurations

Sources: [configs/model/matcha.yaml:1-17]()

## Basic Training Workflow

### 1. Data Preparation

First, prepare your dataset and create file lists:

```bash
# Example for LJSpeech
# Download and extract LJSpeech to data/LJSpeech-1.1
# Prepare filelists in data/filelists/
```

Update your dataset configuration in `configs/data/ljspeech.yaml` to point to your file lists:

```yaml
train_filelist_path: data/filelists/ljs_audio_text_train_filelist.txt
valid_filelist_path: data/filelists/ljs_audio_text_val_filelist.txt
```

### 2. Compute Data Statistics

Compute normalization statistics for your dataset:

```bash
matcha-data-stats -i ljspeech.yaml
# Output: {'mel_mean': -5.53662231756592, 'mel_std': 2.1161014277038574}
```

Update these values in your dataset configuration file.

Sources: [README.md:143-157]()

### 3. Run Training

To start training, run one of the following commands:

```bash
# Using Make
make train-ljspeech

# Using Python directly
python matcha/train.py experiment=ljspeech
```

The training process is managed by PyTorch Lightning, which handles:
- Training and validation loops
- Checkpoint saving
- Logging metrics
- Visualization

Sources: [README.md:163-171](), [matcha/models/baselightningmodule.py:19-211]()

## Training Process Architecture

During training, data flows through the Matcha-TTS model as follows:

```mermaid
flowchart TD
    subgraph "Training Data Flow"
        direction LR
        Dataset["TextMelDataModule"] --> Batch["Batch Data"]
        Batch --> |"x, x_lengths"| Encoder["Text Encoder"]
        Batch --> |"y, y_lengths"| GroundTruth["Ground Truth Mels"]
        Batch --> |"spks"| SpeakerEmb["Speaker Embedding"]
        
        Encoder --> EncoderOut["Encoded Features"]
        Encoder --> DurPred["Duration Predictions"]
        
        EncoderOut --> |"Path Alignment"| CFM["Conditional Flow Matching"]
        GroundTruth --> CFM
        SpeakerEmb --> CFM
        
        DurPred --> |"dur_loss"| Losses["Loss Functions"]
        CFM --> |"diff_loss"| Losses
        CFM --> |"prior_loss"| Losses
        
        Losses --> TotalLoss["Total Loss"]
        TotalLoss --> Optimization["Optimizer Step"]
    end
```

The training process computes three main losses:
- Duration loss (`dur_loss`): Loss for duration prediction
- Diffusion loss (`diff_loss`): Main CFM loss for mel-spectrogram generation
- Prior loss (`prior_loss`): Ensures proper distribution of generated spectrograms

Sources: [matcha/models/baselightningmodule.py:56-74]()

## Advanced Training Scenarios

### Multi-GPU Training

To train with multiple GPUs:

```bash
python matcha/train.py experiment=ljspeech trainer.devices=[0,1]
```

This distributes training across specified GPUs, accelerating the process.

### Memory-Optimized Training

For machines with limited GPU memory:

```bash
python matcha/train.py experiment=ljspeech_min_memory
```

This configuration adjusts batch sizes and other parameters to reduce memory usage.

Sources: [README.md:173-183]()

### Training with Extracted Alignments

Matcha-TTS allows training with pre-extracted phoneme alignments:

1. Extract alignments from a trained model:
   ```bash
   python matcha/utils/get_durations_from_trained_model.py -i ljspeech.yaml -c matcha_ljspeech.ckpt
   # Or using the CLI command
   matcha-tts-get-durations -i ljspeech.yaml -c matcha_ljspeech.ckpt
   ```

2. Enable duration loading in your configuration:
   ```yaml
   # configs/data/ljspeech.yaml
   load_durations: True
   ```

3. Train using this configuration:
   ```bash
   python matcha/train.py experiment=ljspeech_from_durations
   ```

Sources: [README.md:270-289]()

## Monitoring and Visualization

During training, the following metrics are tracked:

| Metric Group | Metrics |
|--------------|---------|
| Loss         | Train loss, Validation loss |
| Sub-losses   | Duration loss, Prior loss, Diffusion loss |
| Gradient     | Gradient norms for different components |
| Visuals      | Generated spectrograms, Alignments |

PyTorch Lightning's logger (typically TensorBoard) captures these metrics, allowing you to monitor training progress.

```mermaid
flowchart TD
    subgraph "Training Monitoring"
        direction TB
        Train["Training Loop"] --> Logger["TensorBoard Logger"]
        Logger --> |"Log Metrics"| Metrics["Loss Metrics"]
        Logger --> |"Log Images"| Visuals["Spectrograms & Alignments"]
        
        Metrics --> |"Monitor"| User["User/Developer"]
        Visuals --> |"Inspect"| User
        User --> |"Adjust Parameters"| Train
    end
```

Sources: [matcha/models/baselightningmodule.py:79-210]()

## Model Components and Training

The training process involves several key model components:

```mermaid
classDiagram
    class MatchaTTS {
        +TextEncoder encoder
        +CFM decoder
        +Embedding spk_emb
        +forward()
        +synthesise()
    }
    
    class BaseLightningClass {
        +training_step()
        +validation_step()
        +configure_optimizers()
        +get_losses()
    }
    
    class TextEncoder {
        +Encoder text_encoder
        +DurationPredictor duration_predictor
        +forward()
    }
    
    class CFM {
        +Decoder estimator
        +forward()
        +compute_loss()
    }
    
    class TextMelDataModule {
        +setup()
        +train_dataloader()
        +val_dataloader()
    }
    
    BaseLightningClass <|-- MatchaTTS
    MatchaTTS "1" *-- "1" TextEncoder
    MatchaTTS "1" *-- "1" CFM
    BaseLightningClass ..> TextMelDataModule : uses
```

Each component plays a specific role during training:
- `BaseLightningClass`: Handles training/validation loops and optimization
- `MatchaTTS`: The main model that integrates encoder and decoder 
- `TextEncoder`: Encodes text and predicts durations
- `CFM`: Performs conditional flow matching to generate mel spectrograms
- `TextMelDataModule`: Loads and processes data for training

Sources: [matcha/models/baselightningmodule.py:19-211](), [configs/model/matcha.yaml:8-16]()

## After Training

Once training is complete, you can:

1. Synthesize speech using your custom-trained model:
   ```bash
   matcha-tts --text "Your text here" --checkpoint_path path/to/your/checkpoint.ckpt
   ```

2. Export your model to ONNX for faster inference:
   ```bash
   python -m matcha.onnx.export your_checkpoint.ckpt model.onnx --n-timesteps 5
   ```

For more information on ONNX export and inference, see [ONNX Export and Inference](#3.3).

Sources: [README.md:187-190](), [README.md:191-253]()

## Conclusion

Training a Matcha-TTS model involves preparing your data, computing statistics, configuring your experiment, and running the training process. The modular design using PyTorch Lightning and Hydra makes it easy to customize training for different datasets and requirements.

For more specific information about data preparation, see [Data Preparation](#4.1), and for configuration details, see [Configuration](#4.2).

---

