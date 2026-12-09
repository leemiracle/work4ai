<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangXInFD/SpeechTokenizer · page 5 Configuration · fetched 2026-12-09 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/spt_base_cfg.json](config/spt_base_cfg.json)

</details>



This document explains the configuration system used throughout the SpeechTokenizer codebase. The configuration controls all aspects of model architecture, training parameters, data processing, and loss functions through a centralized JSON configuration file.

For information about the training system that uses these configurations, see [Training System](#3). For data preprocessing configuration usage, see [HuBERT Representation Extraction](#4.1).

## Configuration System Overview

The SpeechTokenizer configuration system is centered around a single JSON configuration file that defines parameters for all system components. The main configuration file is located at [config/spt_base_cfg.json:1-54]() and contains approximately 50 parameters organized into logical groups.

### Configuration Flow Diagram

```mermaid
graph TD
    CONFIG["spt_base_cfg.json<br/>Central Configuration"]
    
    subgraph "Model Components"
        MODEL["SpeechTokenizer<br/>Model Initialization"]
        ENCODER["SEANetEncoder<br/>Architecture Parameters"]
        RVQ["ResidualVectorQuantizer<br/>Quantization Config"]
        DECODER["SEANetDecoder<br/>Architecture Parameters"]
    end
    
    subgraph "Training Components"
        TRAINER["SpeechTokenizerTrainer<br/>Training Orchestration"]
        OPTIMIZER["Optimizers<br/>Learning Rate & Schedules"]
        LOSSES["Loss Functions<br/>Loss Weights & Types"]
    end
    
    subgraph "Data Processing"
        DATASET["audioDataset<br/>Data Loading Parameters"]
        HUBERT_EXTRACT["hubert_rep_extract.py<br/>Preprocessing Config"]
        SEMANTIC["Semantic Teacher<br/>HuBERT Configuration"]
    end
    
    CONFIG --> MODEL
    CONFIG --> TRAINER
    CONFIG --> DATASET
    CONFIG --> HUBERT_EXTRACT
    
    MODEL --> ENCODER
    MODEL --> RVQ
    MODEL --> DECODER
    
    TRAINER --> OPTIMIZER
    TRAINER --> LOSSES
    
    HUBERT_EXTRACT --> SEMANTIC
```

Sources: [config/spt_base_cfg.json:1-54](), [README.md:130-146]()

## Configuration Parameter Categories

The configuration parameters are organized into several logical categories that correspond to different system components:

### Model Architecture Parameters

```mermaid
graph LR
    subgraph "Architecture Config"
        FILTERS["n_filters: 64<br/>Base Filter Count"]
        STRIDES["strides: [8,5,4,2]<br/>Encoder Stride Pattern"]
        DIM["dimension: 1024<br/>Hidden Dimension"]
        SEM_DIM["semantic_dimension: 768<br/>Semantic Feature Size"]
    end
    
    subgraph "Network Structure"
        LSTM["lstm_layers: 2<br/>LSTM Stack Depth"]
        RESIDUAL["n_residual_layers: 1<br/>Residual Block Count"]
        ACTIVATION["activation: ELU<br/>Activation Function"]
        BIDIR["bidirectional: true<br/>LSTM Direction"]
    end
    
    subgraph "Quantization"
        CODEBOOK["codebook_size: 1024<br/>VQ Codebook Size"]
        N_Q["n_q: 8<br/>RVQ Layer Count"]
        DILATION["dilation_base: 2<br/>Convolution Dilation"]
        KERNEL["residual_kernel_size: 3<br/>Residual Kernel Size"]
    end
```

Sources: [config/spt_base_cfg.json:2-13]()

| Parameter | Value | Description |
|-----------|-------|-------------|
| `n_filters` | 64 | Base number of convolutional filters |
| `strides` | [8,5,4,2] | Stride pattern for encoder layers |
| `dimension` | 1024 | Hidden dimension size |
| `semantic_dimension` | 768 | Dimension of semantic features (HuBERT output) |
| `bidirectional` | true | Whether LSTM layers are bidirectional |
| `lstm_layers` | 2 | Number of LSTM layers |
| `activation` | "ELU" | Activation function type |
| `codebook_size` | 1024 | Size of vector quantization codebooks |
| `n_q` | 8 | Number of residual quantization layers |

### Audio Processing Parameters

```mermaid
graph TB
    subgraph "Spectral Analysis"
        N_FFT["n_fft: 1024<br/>FFT Window Size"]
        HOP["hop_size: 240<br/>STFT Hop Length"]
        WIN["win_size: 1024<br/>Window Size"]
        FREQ["num_freq: 1025<br/>Frequency Bins"]
    end
    
    subgraph "Mel Spectrogram"
        MELS["num_mels: 80<br/>Mel Filter Banks"]
        FMIN["fmin: 0<br/>Minimum Frequency"]
        FMAX["fmax: 8000<br/>Maximum Frequency"]
        FMAX_LOSS["fmax_for_loss: null<br/>Loss Computation Limit"]
    end
    
    subgraph "Audio Format"
        SR["sample_rate: 16000<br/>Audio Sample Rate"]
        SEG["segment_size: 48000<br/>Training Segment Length"]
    end
```

Sources: [config/spt_base_cfg.json:15-22](), [config/spt_base_cfg.json:36](), [config/spt_base_cfg.json:46]()

### Loss Function Configuration

The configuration defines multiple loss functions and their relative weights:

| Loss Type | Parameter | Value | Purpose |
|-----------|-----------|-------|---------|
| Mel Spectrogram | `mel_loss_lambdas` | [45, 1, 1, 1] | Multi-scale mel loss weights |
| Reconstruction | `recon_loss_lambda` | 500 | L1 waveform reconstruction weight |
| Commitment | `commitment_loss_lambda` | 10 | VQ commitment loss weight |
| Distillation | `distill_loss_lambda` | 120 | Semantic distillation weight |
| Distillation Type | `distill_type` | "d_axis" | Distillation axis (d_axis or t_axis) |

Sources: [config/spt_base_cfg.json:23-28]()

### Training Parameters

```mermaid
graph TD
    subgraph "Dataset Configuration"
        TRAIN_FILES["train_files<br/>Training File List"]
        VALID_FILES["valid_files<br/>Validation File List"]
        BATCH["batch_size: 6<br/>Training Batch Size"]
        WORKERS["num_workers: 8<br/>Data Loading Workers"]
    end
    
    subgraph "Optimization"
        LR["learning_rate: 1e-4<br/>Base Learning Rate"]
        BETAS["betas: [0.9, 0.99]<br/>Adam Beta Parameters"]
        DECAY["lr_decay: 0.98<br/>Learning Rate Decay"]
        WD["wd: 0<br/>Weight Decay"]
    end
    
    subgraph "Training Control"
        EPOCHS["epochs: 10<br/>Training Epochs"]
        SEED["seed: 1234<br/>Random Seed"]
        LOG["log_steps: 100<br/>Logging Frequency"]
        SAVE["save_model_steps: 2500<br/>Checkpoint Frequency"]
    end
```

Sources: [config/spt_base_cfg.json:33-53]()

### Semantic Teacher Configuration

The configuration specifies parameters for the HuBERT semantic teacher model:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `semantic_model_path` | "/remote-home/share/models/hubert/ls_960/hubert-base-ls960" | Path to HuBERT model |
| `semantic_model_layer` | "avg" | Layer selection strategy ("avg" for average across all layers) |

Sources: [config/spt_base_cfg.json:30-31]()

## Configuration Usage in Code

### Model Initialization

The configuration is used to initialize the `SpeechTokenizer` model:

```python
# From README example
with open('<CONFIG_FILE_PATH>') as f:
    cfg = json.load(f)

generator = SpeechTokenizer(cfg)
```

### Trainer Configuration

The `SpeechTokenizerTrainer` uses the same configuration object:

```python
trainer = SpeechTokenizerTrainer(generator=generator,
                                discriminators=discriminators,
                                cfg=cfg)
```

Sources: [README.md:130-146]()

### Data Preprocessing Configuration

The configuration is also referenced in data preprocessing scripts, particularly for HuBERT representation extraction where `semantic_model_path` and `semantic_model_layer` are used to configure the semantic teacher model.

Sources: [README.md:114-121]()

## Configuration File Structure

```mermaid
graph TD
    ROOT["spt_base_cfg.json"]
    
    subgraph "Model Architecture"
        ARCH_PARAMS["Architecture Parameters<br/>n_filters, strides, dimension<br/>lstm_layers, activation"]
        QUANT_PARAMS["Quantization Parameters<br/>codebook_size, n_q"]
    end
    
    subgraph "Audio Processing"
        AUDIO_PARAMS["Audio Parameters<br/>sample_rate, segment_size"]
        SPEC_PARAMS["Spectral Parameters<br/>n_fft, hop_size, num_mels"]
    end
    
    subgraph "Training Configuration"
        OPT_PARAMS["Optimizer Parameters<br/>learning_rate, betas, lr_decay"]
        DATA_PARAMS["Data Parameters<br/>train_files, valid_files, batch_size"]
        LOG_PARAMS["Logging Parameters<br/>log_steps, save_model_steps"]
    end
    
    subgraph "Loss Configuration"
        LOSS_WEIGHTS["Loss Weights<br/>mel_loss_lambdas, recon_loss_lambda"]
        DISTILL_CONFIG["Distillation Config<br/>distill_loss_lambda, distill_type"]
    end
    
    subgraph "Semantic Teacher"
        SEMANTIC_CONFIG["Semantic Configuration<br/>semantic_model_path, semantic_model_layer"]
    end
    
    ROOT --> ARCH_PARAMS
    ROOT --> QUANT_PARAMS
    ROOT --> AUDIO_PARAMS
    ROOT --> SPEC_PARAMS
    ROOT --> OPT_PARAMS
    ROOT --> DATA_PARAMS
    ROOT --> LOG_PARAMS
    ROOT --> LOSS_WEIGHTS
    ROOT --> DISTILL_CONFIG
    ROOT --> SEMANTIC_CONFIG
```

Sources: [config/spt_base_cfg.json:1-54]()

The configuration system provides a centralized way to control all aspects of the SpeechTokenizer system, from model architecture to training parameters, ensuring consistency across different components and making experimentation straightforward through parameter modifications.

---

