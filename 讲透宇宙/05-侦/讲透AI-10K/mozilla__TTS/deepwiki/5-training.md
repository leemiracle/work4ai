<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla/TTS · page 5 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_attention_masks.py](TTS/bin/compute_attention_masks.py)
- [TTS/bin/train_glow_tts.py](TTS/bin/train_glow_tts.py)
- [TTS/bin/train_speedy_speech.py](TTS/bin/train_speedy_speech.py)
- [TTS/bin/train_tacotron.py](TTS/bin/train_tacotron.py)
- [TTS/bin/train_vocoder_gan.py](TTS/bin/train_vocoder_gan.py)
- [TTS/bin/train_vocoder_wavegrad.py](TTS/bin/train_vocoder_wavegrad.py)
- [TTS/bin/train_vocoder_wavernn.py](TTS/bin/train_vocoder_wavernn.py)
- [TTS/tts/configs/config.json](TTS/tts/configs/config.json)
- [TTS/tts/configs/glow_tts_gated_conv.json](TTS/tts/configs/glow_tts_gated_conv.json)
- [TTS/tts/datasets/TTSDataset.py](TTS/tts/datasets/TTSDataset.py)
- [TTS/tts/layers/common_layers.py](TTS/tts/layers/common_layers.py)
- [TTS/tts/layers/generic/res_conv_bn.py](TTS/tts/layers/generic/res_conv_bn.py)
- [TTS/tts/layers/losses.py](TTS/tts/layers/losses.py)
- [TTS/tts/utils/speakers.py](TTS/tts/utils/speakers.py)
- [TTS/tts/utils/ssim.py](TTS/tts/utils/ssim.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/training.py](TTS/utils/training.py)
- [TTS/vocoder/configs/universal_fullband_melgan.json](TTS/vocoder/configs/universal_fullband_melgan.json)

</details>



This page provides a comprehensive overview of the training process in Mozilla TTS. It covers how to train both text-to-speech (TTS) models and vocoder models. For information about data preparation specifically, see [Data Preparation](#5.1), and for deployment of trained models, see [Deployment](#6).

## Training Pipeline Overview

Mozilla TTS provides a modular training framework that supports various TTS and vocoder models. The training process generally follows these steps:

```mermaid
flowchart TD
    Config["Configuration Loading"] --> DataPrep["Data Preparation"]
    DataPrep --> ModelSetup["Model Setup"]
    ModelSetup --> Training["Training Loop"]
    Training --> Evaluation["Evaluation"]
    Training --> Checkpoint["Checkpointing"]
    
    subgraph Components
        LossFunc["Loss Functions"]
        Optimizer["Optimizers"]
        Scheduler["LR Schedulers"]
        AudioProc["Audio Processor"]
    end
    
    LossFunc --> Training
    Optimizer --> Training
    Scheduler --> Training
    AudioProc --> DataPrep
    AudioProc --> Evaluation
```

Sources: `TTS/bin/train_tacotron.py`, `TTS/bin/train_glow_tts.py`, `TTS/bin/train_speedy_speech.py`

## Training Configuration

Training configurations are specified in JSON files that define model architecture, training parameters, audio processing settings, optimization strategies, and more.

Key configuration components include:

| Configuration Section | Description | Example Parameters |
|-----------------------|-------------|-------------------|
| Audio | Audio processing parameters | `sample_rate`, `num_mels`, `fft_size`, etc. |
| Model | Model architecture details | `model` (e.g., "Tacotron2", "glow_tts"), architecture-specific params |
| Training | Training settings | `batch_size`, `epochs`, `seq_len_norm`, `mixed_precision` |
| Optimizer | Optimization algorithm config | `lr`, `wd` (weight decay), `grad_clip`, `warmup_steps` |
| Loss | Loss function parameters | Various loss weights and configurations |
| Validation | Evaluation settings | `run_eval`, `test_delay_epochs` |

Example configuration (abbreviated):

```json
{
  "model": "Tacotron2",
  "batch_size": 32,
  "epochs": 1000,
  "lr": 0.0001,
  "optimizer": "RAdam",
  "mixed_precision": true,
  "audio": {
    "sample_rate": 22050,
    "num_mels": 80,
    "fft_size": 1024
  }
}
```

Sources: `TTS/tts/configs/config.json`, `TTS/tts/configs/glow_tts_gated_conv.json`, `TTS/vocoder/configs/universal_fullband_melgan.json`

## Data Loading and Processing

The training pipeline uses specialized dataset classes to load and preprocess audio and text data. The data flow is organized as follows:

```mermaid
flowchart LR
    MetaData["Metadata Files"] --> Loader["Data Loader"]
    AudioFiles["Audio Files"] --> Loader
    Loader --> Dataset["Dataset Class"]
    Dataset --> Collate["Collate Function"]
    Collate --> BatchedData["Batched Data"]
    
    subgraph DataProcessing
        AP["AudioProcessor"] --> MelSpec["Mel Spectrograms"]
        TextCleaner["Text Cleaner"] --> Phonemes["Phonemes"]
        Phonemes --> TextSeq["Text Sequences"]
    end
    
    AP --> Dataset
    TextCleaner --> Dataset
```

The `MyDataset` class in `TTSDataset.py` handles:
- Loading and processing text data
- Converting text to phonemes (if enabled)
- Loading audio files
- Computing spectrograms
- Handling alignments

For multi-speaker models, the dataset also manages speaker mappings and embeddings.

Sources: `TTS/tts/datasets/TTSDataset.py`, `TTS/bin/train_tacotron.py:42-82`, `TTS/bin/train_glow_tts.py:40-80`

## Loss Functions

Mozilla TTS implements various loss functions for different model architectures:

### TTS Model Losses

```mermaid
graph TD
    subgraph "Tacotron Losses"
        TacotronLoss["TacotronLoss"] --> |contains| L1Loss["L1 Loss Masked"]
        TacotronLoss --> |contains| MSELoss["MSE Loss Masked"]
        TacotronLoss --> |contains| GALoss["Guided Attention Loss"]
        TacotronLoss --> |contains| BCELoss["BCE Loss (StopNet)"]
        TacotronLoss --> |contains| DSLoss["Differential Spectral Loss"]
        TacotronLoss --> |contains| SSIMLoss["SSIM Loss"]
    end
    
    subgraph "Glow-TTS Losses"
        GlowTTSLoss["GlowTTSLoss"] --> |contains| NLLLoss["Negative Log-Likelihood"]
        GlowTTSLoss --> |contains| DurLoss["Duration Loss"]
    end
    
    subgraph "SpeedySpeech Losses"
        SSLoss["SpeedySpeechLoss"] --> |contains| SSL1["L1 Loss"]
        SSLoss --> |contains| SSSSIM["SSIM Loss"]
        SSLoss --> |contains| SSHuber["Huber Loss"]
    end
```

### Vocoder Model Losses

Various vocoder models use different loss functions including:
- L1/MSE reconstruction loss
- Adversarial losses (for GAN-based models)
- Feature matching losses
- Multi-resolution STFT loss

Most loss functions are implemented with masking to handle variable-length sequences properly.

Sources: `TTS/tts/layers/losses.py`, `TTS/vocoder/layers/losses.py`

## Training Loop

The training process consists of training and evaluation loops. Let's examine the core training loop structure:

```mermaid
flowchart TD
    Start["Start Training"] --> LoadData["Load Data Batch"]
    LoadData --> FormatData["Format Data"]
    FormatData --> Forward["Forward Pass"]
    Forward --> Loss["Calculate Loss"]
    Loss --> Backward["Backward Pass"]
    Backward --> Optimize["Optimizer Step"]
    Optimize --> UpdateLR["Update Learning Rate"]
    UpdateLR --> Log["Log Metrics"]
    Log --> Visualize["Visualize (if step interval)"]
    Visualize --> Checkpoint["Save Checkpoint (if step interval)"]
    Checkpoint --> NextStep{"Next Step?"}
    NextStep -->|Yes| LoadData
    NextStep -->|No| NextEpoch{"Next Epoch?"}
    NextEpoch -->|Yes| Start
    NextEpoch -->|No| End["End Training"]
```

Key components of the training loop:

1. **Data loading**: Batches are loaded using DataLoader
2. **Forward pass**: Model generates predictions
3. **Loss calculation**: Using appropriate loss functions
4. **Optimization**: Backward pass and parameter updates
5. **Logging**: Record metrics, visualize spectrograms and alignments
6. **Checkpointing**: Save model weights periodically

The training loop is implemented with support for:
- Mixed precision training (using PyTorch AMP)
- Distributed training across multiple GPUs
- Gradient clipping to prevent exploding gradients
- Learning rate scheduling (including NoamLR scheduler)
- TensorBoard logging for visualization

Sources: `TTS/bin/train_tacotron.py:133-328`, `TTS/bin/train_glow_tts.py:161-320`, `TTS/utils/training.py`

## Model-Specific Training

Mozilla TTS supports training various model architectures, each with specific considerations:

### Tacotron/Tacotron2 Training

Tacotron models convert text to mel spectrograms using attention mechanisms:

```mermaid
flowchart LR
    Text["Text Input"] --> Encoder["Encoder"]
    Encoder --> Attention["Attention Mechanism"]
    Attention --> Decoder["Decoder"]
    Decoder --> PostNet["PostNet"]
    PostNet --> MelSpec["Mel Spectrogram"]
    
    StopNet["StopNet"] --> EndFlag["End-of-sequence Flag"]
    Decoder --> StopNet
```

Tacotron training includes:
- Separate optimization for StopNet (optional)
- Guided attention loss (optional)
- Teacher forcing during training
- Gradual reduction of reduction factor and increased batch size during training

Sources: `TTS/bin/train_tacotron.py`

### Glow-TTS Training

Glow-TTS uses a flow-based approach for faster and more robust training:

```mermaid
flowchart LR
    Text["Text Input"] --> TextEnc["Text Encoder"]
    TextEnc --> Duration["Duration Predictor"]
    TextEnc --> Flow["Flow Blocks"]
    Duration --> Alignment["Duration-based Alignment"]
    Alignment --> Flow
    Flow --> MelSpec["Mel Spectrogram"]
```

Glow-TTS training includes:
- Data-dependent initialization for flow layers
- Monotonic alignment search (optional)
- Negative log-likelihood and duration loss optimization

Sources: `TTS/bin/train_glow_tts.py`

### SpeedySpeech Training

SpeedySpeech is a non-autoregressive model focused on fast inference:

```mermaid
flowchart LR
    Text["Text Input"] --> TextEnc["Text Encoder"]
    TextEnc --> Duration["Duration Predictor"]
    TextEnc --> UpSample["Upsampling"]
    Duration --> UpSample
    UpSample --> MelDec["Mel Decoder"]
    MelDec --> MelSpec["Mel Spectrogram"]
```

SpeedySpeech training includes:
- Duration prediction training
- L1, SSIM, and Huber loss components
- Feed-forward architecture for parallel computation

Sources: `TTS/bin/train_speedy_speech.py`

### Vocoder Training

Vocoder models convert mel spectrograms to audio waveforms:

```mermaid
flowchart LR
    MelSpec["Mel Spectrogram"] --> Vocoder["Vocoder Model"]
    Vocoder --> Audio["Audio Waveform"]
    
    subgraph "Vocoder Types"
        WaveRNN["WaveRNN"]
        WaveGrad["WaveGrad"]
        MelGAN["MelGAN"]
        HifiGAN["HifiGAN"]
    end
```

Vocoder training specifics:
- **WaveRNN**: Autoregressive model with discretized mixture of logistics loss
- **WaveGrad**: Noise-to-signal model with diffusion-based generation
- **GAN-based vocoders**: Adversarial training with generator and discriminator networks

Sources: `TTS/bin/train_vocoder_wavernn.py`, `TTS/bin/train_vocoder_wavegrad.py`, `TTS/bin/train_vocoder_gan.py`

## Evaluation and Checkpointing

During training, models are periodically evaluated on a validation set:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> LoadData["Load Validation Data"]
    LoadData --> NoGrad["Disable Gradient Calculation"]
    NoGrad --> Forward["Forward Pass"]
    Forward --> Loss["Calculate Validation Loss"]
    Loss --> Synth["Synthesize Test Samples"]
    Synth --> Log["Log Metrics"]
    Log --> Visual["Generate Visualizations"]
    Visual --> Audio["Generate Audio Samples"]
    Audio --> End["End Evaluation"]
```

The evaluation process:
1. Computes validation losses
2. Generates spectrograms and alignments for visualization
3. Synthesizes audio from predefined test sentences
4. Logs metrics to TensorBoard
5. Saves model checkpoints based on best validation loss

Models are saved in checkpoint files that contain:
- Model weights
- Optimizer state
- Learning rate scheduler state
- Current step/epoch information
- Loss values
- AMP scaler state (if using mixed precision)

Sources: `TTS/bin/train_tacotron.py:331-491`, `TTS/bin/train_glow_tts.py:323-468`, `TTS/tts/utils/io.py`

## Mixed Precision Training

Mozilla TTS supports mixed precision training using PyTorch's AMP (Automatic Mixed Precision) to speed up training and reduce memory usage:

```mermaid
flowchart LR
    Input["Input Data"] --> AMP["torch.cuda.amp.autocast"]
    AMP --> Forward["Forward Pass (FP16)"]
    Forward --> Loss["Loss Calculation"]
    Loss --> Scaler["GradScaler.scale(loss)"]
    Scaler --> Backward["Backward Pass"]
    Backward --> Unscale["GradScaler.unscale_(optimizer)"]
    Unscale --> Clip["Gradient Clipping"]
    Clip --> Step["GradScaler.step(optimizer)"]
    Step --> Update["GradScaler.update()"]
```

When mixed precision is enabled (`mixed_precision: true` in config):
1. Model computations are performed in FP16 where possible
2. Loss scaling prevents underflow in gradients
3. Optimizer updates use FP32 for accuracy

Sources: `TTS/bin/train_tacotron.py:162-207`, `TTS/bin/train_glow_tts.py:186-208`

## Multi-GPU Training

Mozilla TTS supports distributed training across multiple GPUs using either:
- PyTorch's DistributedDataParallel (DDP) for Glow-TTS
- Gradient allreduce for Tacotron models

This enables efficient scaling of training to multiple GPUs with appropriate synchronization of gradients and model updates.

Sources: `TTS/bin/train_tacotron.py:504-575`, `TTS/bin/train_glow_tts.py:531-534`, `TTS/utils/distribute.py`

## Monitoring Training Progress

Training progress is monitored through various mechanisms:

1. **Console logging**: Regular updates on training metrics
2. **TensorBoard logging**: Loss curves, spectrograms, alignments, and audio samples
3. **Model checkpoints**: Saved periodically and on best validation loss
4. **Test synthesis**: Generation of audio from test sentences

TensorBoard visualizations include:
- Training and validation loss curves
- Model parameter statistics
- Generated and ground truth spectrograms
- Attention alignments
- Audio samples

Sources: `TTS/utils/console_logger.py`, `TTS/utils/tensorboard_logger.py`

## Command-Line Usage

Training is initiated via command-line scripts with options for configuration, restoration from checkpoints, and distributed training:

```bash
python TTS/bin/train_tacotron.py --config_path config.json
```

Common command-line options:
- `--config_path`: Path to configuration JSON file
- `--continue_path`: Path to folder with existing training to continue
- `--restore_path`: Path to specific checkpoint to restore from
- `--debug`: Run without verifying commit integrity
- Distributed training options: `--rank`, `--group_id`

Sources: `TTS/bin/train_tacotron.py:643-676`, `TTS/bin/train_glow_tts.py:569-601`

## Tips for Successful Training

1. **Dataset quality**: Clean, consistent datasets yield better results
2. **Model selection**: Choose appropriate model for your use case
3. **Hyperparameter tuning**: Adjust batch size, learning rate and loss weights
4. **Gradual training**: For Tacotron, gradually reduce the reduction factor and increase batch size
5. **Mixed precision**: Enable for faster training on modern GPUs
6. **Phoneme inputs**: Use phonemes instead of raw characters for better pronunciation
7. **Monitoring alignments**: For attention-based models, check alignment quality regularly

Sources: `TTS/tts/configs/config.json:67`, `TTS/bin/train_tacotron.py:600-616`

---

