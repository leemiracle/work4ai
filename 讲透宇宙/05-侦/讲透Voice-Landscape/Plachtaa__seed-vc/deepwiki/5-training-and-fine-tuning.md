<!-- source: DeepWiki mcp.deepwiki.com · repo Plachtaa/seed-vc · page 5 Training and Fine-tuning · fetched 2026-12-09 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This page documents the training and fine-tuning process for Seed-VC models. Seed-VC supports fine-tuning on custom data to improve voice conversion quality for specific speakers. The fine-tuning process is designed to be efficient, requiring minimal data (as little as 1 utterance per speaker) and training time (as few as 100 steps, approximately 2 minutes on a T4 GPU).

For information on dataset preparation, see [Dataset Preparation](#5.1). For details on evaluating model performance, see [Evaluation](#6).

## Training System Architecture

The training system in Seed-VC consists of several interconnected components that work together to fine-tune voice conversion models.

```mermaid
flowchart TD
    subgraph "Training Data"
        Dataset["Custom Speech Dataset"]
    end

    subgraph "Data Processing"
        DataLoader["FT_Dataset"]
        Preprocessor["Audio Preprocessing"]
        FeatureExtractor["Feature Extraction"]
    end

    subgraph "Model Components"
        ContentEncoder["Content Encoder<br/>(XLSR/Whisper)"]
        StyleExtractor["Style Extractor<br/>(CAMPPlus)"]
        F0Extractor["F0 Extractor<br/>(RMVPE)"]
        Converter["ToneColorConverter"]
        LengthRegulator["Length Regulator"]
        DiTModel["DiT Model (CFM)"]
        Vocoder["Vocoder<br/>(HIFT/BigVGAN/HiFiGAN)"]
    end

    subgraph "Training Loop"
        Optimizer["AdamW Optimizer"]
        LossFunction["CFM Loss + Regularization"]
        Checkpointing["Model Checkpointing"]
    end

    Dataset --> DataLoader
    DataLoader --> Preprocessor
    Preprocessor --> FeatureExtractor
    FeatureExtractor --> ContentEncoder
    FeatureExtractor --> StyleExtractor
    FeatureExtractor --> F0Extractor
    ContentEncoder --> LengthRegulator
    F0Extractor --> LengthRegulator
    LengthRegulator --> DiTModel
    StyleExtractor --> DiTModel
    Converter --> DiTModel
    DiTModel --> LossFunction
    LossFunction --> Optimizer
    Optimizer --> Checkpointing
    Checkpointing --> DiTModel
```

Sources: [train.py:21-397](), [README.md:162-197]()

## Training Process Components

The training system is built around the `Trainer` class which orchestrates all aspects of the fine-tuning process:

```mermaid
classDiagram
    class Trainer {
        +__init__(config_path, pretrained_ckpt_path, data_dir, etc.)
        +build_sv_model(device, config)
        +build_f0_fn(device, config)
        +build_converter(device, config)
        +build_vocoder(device, config)
        +build_semantic_fn(device, config)
        +train_one_step(batch)
        +train_one_epoch()
        +train()
    }
    
    class FT_Dataset {
        +__init__(data_dir, spect_params, sr, etc.)
        +__getitem__(idx)
        +__len__()
    }
    
    class ContentEncoder {
        +Whisper/XLSR variants
    }
    
    class DiTModel {
        +length_regulator
        +cfm
    }
    
    Trainer --> FT_Dataset : uses
    Trainer --> ContentEncoder : builds
    Trainer --> DiTModel : trains
```

Sources: [train.py:21-398]()

### Data Loading

The training process uses the `FT_Dataset` class to load audio data from a specified directory. Key features of the data loading process include:

- Support for various audio formats (`.wav`, `.flac`, `.mp3`, `.m4a`, `.opus`, `.ogg`)
- Automatic filtering of audio files based on length (1-30 seconds)
- Dynamic batch creation with similar-length audio files

Sources: [train.py:53-59](), [README.md:165-170]()

### Model Components

The training process initializes and uses several model components:

1. **Speaker Verification Model (CAMPPlus)**: Extracts speaker embeddings from audio
2. **F0 Extraction Model (RMVPE)**: Extracts pitch information (optional, used for singing voice conversion)
3. **ToneColorConverter**: Provides voice manipulation for training data augmentation
4. **Vocoder (HIFT/BigVGAN/HiFiGAN)**: Converts spectrograms back to audio
5. **Speech Content Encoder (XLSR/Whisper)**: Extracts linguistic content features

Sources: [train.py:120-232]()

### Training Loop

The training loop consists of the following steps:

1. Prepare audio batch and extract features
2. Generate perturbed speech using ToneColorConverter
3. Extract speech content features from original and perturbed speech
4. Optionally extract F0 features if using F0 conditioning
5. Apply length regulation to match feature sequences
6. Create prompts by combining features
7. Extract style vectors from prompt segments
8. Calculate loss using the Conditional Flow Matching (CFM) model
9. Apply backpropagation and update model parameters

Sources: [train.py:234-342](), [train.py:344-397]()

## Training a Custom Model

To fine-tune a Seed-VC model on your own data, follow these steps:

1. **Prepare your dataset**: Collect audio files (1-30 seconds each) and place them in a directory. No specific file structure is required, but ensure audio quality is high and background noise is minimal.

2. **Choose a base model**: Select one of the provided model configurations:
   - `config_dit_mel_seed_uvit_xlsr_tiny.yml` for real-time voice conversion
   - `config_dit_mel_seed_uvit_whisper_small_wavenet.yml` for offline voice conversion
   - `config_dit_mel_seed_uvit_whisper_base_f0_44k.yml` for singing voice conversion

3. **Run the training script** with appropriate parameters:

```bash
python train.py 
--config <path-to-config> 
--dataset-dir <path-to-data>
--run-name <run-name>
--batch-size 2
--max-steps 1000
--max-epochs 1000
--save-every 500
--num-workers 0
```

The key parameters include:
- `config`: Path to model configuration file
- `dataset-dir`: Path to directory containing audio files
- `run-name`: Name for this training run (used for saving checkpoints)
- `batch-size`: Number of samples per batch (adjust based on GPU memory)
- `max-steps`: Maximum number of training steps
- `max-epochs`: Maximum number of training epochs
- `save-every`: Interval for saving checkpoints
- `num-workers`: Number of workers for data loading (set to 0 for Windows)

Sources: [README.md:162-197](), [train.py:401-437]()

## Training Parameters and Optimization

The training process uses the AdamW optimizer with a learning rate of 0.00001. Gradient clipping is applied to prevent instability during training. The loss function combines the Conditional Flow Matching (CFM) loss with commitment and codebook regularization terms.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Learning Rate | 0.00001 | Base learning rate for optimizer |
| Batch Size | 2 (customizable) | Number of samples per batch |
| Gradient Clipping | 10.0 | Maximum gradient norm |
| Loss Smoothing Rate | 0.99 | EMA rate for loss reporting |
| Commitment Loss Weight | 0.05 | Weight for commitment loss |
| Codebook Loss Weight | 0.15 | Weight for codebook loss |

Sources: [train.py:68-71](), [train.py:327-340]()

## Checkpoint Management

The training system automatically manages checkpoints:

1. Checkpoints are saved at regular intervals specified by `save-every`
2. The system maintains the most recent two checkpoints to save disk space
3. A final model is saved as `ft_model.pth` at the end of training
4. Training can be resumed from the latest checkpoint if interrupted

The checkpoint files are stored in the directory specified by `log_dir/run_name`.

Sources: [train.py:360-380](), [train.py:391-397]()

## V2 Model Training

For V2 models, a different training script (`train_v2.py`) is used with similar parameters but some additional features:

```bash
accelerate launch train_v2.py 
--dataset-dir <path-to-data>
--run-name <run-name>
--batch-size 2
--max-steps 1000
--max-epochs 1000
--save-every 500
--num-workers 0
--train-cfm
```

The V2 training script supports multi-GPU training through the Hugging Face Accelerate library.

Sources: [README.md:199-211]()

## Model Variants and Use Cases

Seed-VC offers several model variants for different use cases:

| Version | Model Name | Purpose | Speech Content Encoder | Vocoder | Parameters | Special Features |
|---------|------------|---------|------------------------|---------|------------|------------------|
| v1.0 | seed-uvit-tat-xlsr-tiny | Real-time VC | XLSR-large | HIFT | 25M | Optimized for real-time use |
| v1.0 | seed-uvit-whisper-small-wavenet | Offline VC | Whisper-small | BigVGAN | 98M | Better quality for offline use |
| v1.0 | seed-uvit-whisper-base | Singing VC | Whisper-small | BigVGAN | 200M | F0 conditioning for singing |
| v2.0 | hubert-bsqvae-small | Voice & Accent VC | ASTRAL-Quantization | BigVGAN | 67M(CFM) + 90M(AR) | Better source suppression |

When fine-tuning, choose the model that best matches your use case requirements.

Sources: [README.md:37-45]()

## Using Fine-tuned Models

After training, the fine-tuned model can be used for inference:

1. The final model is saved as `ft_model.pth` in the directory `./runs/<run-name>/`
2. The configuration file is copied to the same directory
3. To use the model, specify the checkpoint and config paths in the inference commands:

```bash
python inference.py --source <source-wav> --target <reference-wav> --output <output-dir> --checkpoint ./runs/<run-name>/ft_model.pth --config ./runs/<run-name>/<config-file>
```

Similar parameters can be used with the web UI:

```bash
python app_vc.py --checkpoint ./runs/<run-name>/ft_model.pth --config ./runs/<run-name>/<config-file>
```

Sources: [README.md:212-216](), [README.md:99-112]()

---

