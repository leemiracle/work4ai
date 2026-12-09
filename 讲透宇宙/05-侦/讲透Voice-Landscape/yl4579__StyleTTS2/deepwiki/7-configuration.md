<!-- source: DeepWiki mcp.deepwiki.com · repo yl4579/StyleTTS2 · page 7 Configuration · fetched 2026-12-09 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configs/config.yml](Configs/config.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document explains the configuration system in StyleTTS 2, detailing how to configure the model for different training scenarios and inference. It covers the structure of configuration files, important parameters, and recommendations for common use cases.

For information about the model architecture itself, see [System Architecture](#3).

## Configuration File Overview

StyleTTS 2 uses YAML configuration files to define all aspects of model training and inference. The main configuration files are:

1. `config.yml` - For training from scratch
2. `config_ft.yml` - For fine-tuning pre-trained models

These files define parameters for data processing, model architecture, training procedures, loss functions, and optimization settings.

```mermaid
graph TD
    subgraph "Configuration System"
        config["config.yml<br>Main Configuration"]
        config_ft["config_ft.yml<br>Fine-tuning Configuration"]
        
        subgraph "Main Configuration Sections"
            train_params["Training Parameters<br>(epochs, batch_size, etc)"]
            path_params["Paths<br>(logs, models, data)"]
            data_params["Data Parameters<br>(train/val data, OOD data)"]
            preprocess["Preprocessing Parameters<br>(sampling rate, mel specs)"]
            model["Model Parameters<br>(dimensions, architecture)"]
            loss["Loss Parameters<br>(loss weights, schedules)"]
            optim["Optimizer Parameters<br>(learning rates)"]
            slmadv["SLM Adversarial Parameters<br>(batch handling, gradient control)"]
        end
        
        config --> train_params & path_params & data_params & preprocess & model & loss & optim & slmadv
        config_ft --> train_params & path_params & data_params & preprocess & model & loss & optim & slmadv
    end
```

Sources: [Configs/config.yml](), [README.md:58-64]()

## Configuration File Structure

The configuration file is organized into logical sections, each controlling different aspects of the model:

```mermaid
classDiagram
    class StyleTTS2Config {
        +Top Level Parameters
        +data_params
        +preprocess_params
        +model_params
        +loss_params
        +optimizer_params
        +slmadv_params
    }
    
    class TopLevelParams {
        +log_dir: str
        +first_stage_path: str
        +save_freq: int
        +log_interval: int
        +device: str
        +epochs_1st: int
        +epochs_2nd: int
        +batch_size: int
        +max_len: int
    }
    
    class DataParams {
        +train_data: str
        +val_data: str
        +root_path: str
        +OOD_data: str
        +min_length: int
    }
    
    class PreprocessParams {
        +sr: int
        +spect_params: dict
    }
    
    class ModelParams {
        +multispeaker: bool
        +dim_in: int
        +hidden_dim: int
        +max_conv_dim: int
        +style_dim: int
        +decoder: dict
        +slm: dict
        +diffusion: dict
    }
    
    class LossParams {
        +lambda_mel: float
        +lambda_gen: float
        +lambda_slm: float
        +lambda_mono: float
        +lambda_s2s: float
        +TMA_epoch: int
        +lambda_F0: float
        +lambda_norm: float
        +lambda_dur: float
        +lambda_ce: float
        +lambda_sty: float
        +lambda_diff: float
        +diff_epoch: int
        +joint_epoch: int
    }
    
    class OptimizerParams {
        +lr: float
        +bert_lr: float
        +ft_lr: float
    }
    
    class SLMAdvParams {
        +min_len: int
        +max_len: int
        +batch_percentage: float
        +iter: int
        +thresh: int
        +scale: float
        +sig: float
    }
    
    StyleTTS2Config --> TopLevelParams
    StyleTTS2Config --> DataParams
    StyleTTS2Config --> PreprocessParams
    StyleTTS2Config --> ModelParams
    StyleTTS2Config --> LossParams
    StyleTTS2Config --> OptimizerParams
    StyleTTS2Config --> SLMAdvParams
```

Sources: [Configs/config.yml:1-116]()

## Key Configuration Parameters

### Top-Level Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `log_dir` | Directory to save model checkpoints and logs | "Models/LJSpeech" |
| `first_stage_path` | Path to save first stage model | "first_stage.pth" |
| `save_freq` | Save model every N epochs | 2 |
| `log_interval` | Log training metrics every N iterations | 10 |
| `device` | Device to use for training | "cuda" |
| `epochs_1st` | Number of epochs for first stage training | 200 |
| `epochs_2nd` | Number of epochs for second stage training | 100 |
| `batch_size` | Batch size for training | 16 |
| `max_len` | Maximum number of frames for training | 400 |
| `pretrained_model` | Path to pretrained model | "" |

Sources: [Configs/config.yml:1-12]()

### Data Parameters

The `data_params` section configures data paths and preprocessing settings:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `train_data` | Path to training data list file | "Data/train_list.txt" |
| `val_data` | Path to validation data list file | "Data/val_list.txt" |
| `root_path` | Root directory for audio files | "/local/LJSpeech-1.1/wavs" |
| `OOD_data` | Path to out-of-distribution texts for SLM training | "Data/OOD_texts.txt" |
| `min_length` | Minimum text length for OOD samples | 50 |

**Note:** Data list files should follow the format: `filename.wav|transcription|speaker`

Sources: [Configs/config.yml:19-24](), [README.md:56-56](), [README.md:60-60]()

### Preprocessing Parameters

The `preprocess_params` section defines audio processing settings:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sr` | Sampling rate for audio processing | 24000 |
| `spect_params.n_fft` | FFT size for spectrogram | 2048 |
| `spect_params.win_length` | Window length for spectrogram | 1200 |
| `spect_params.hop_length` | Hop length for spectrogram | 300 |

Sources: [Configs/config.yml:26-31]()

### Model Parameters

The `model_params` section defines the model architecture:

```mermaid
graph TD
    subgraph "model_params Configuration"
        direction LR
        main["Main Model Parameters"]
        
        subgraph "Decoder Options"
            decoder["decoder"]
            decoder_type["type: 'istftnet' or 'hifigan'"]
            decoder_params["Architecture Parameters"]
        end
        
        subgraph "SLM Configuration"
            slm["slm"]
            slm_model["model: 'microsoft/wavlm-base-plus'"]
            slm_params["SLM Parameters"]
        end
        
        subgraph "Style Diffusion Configuration"
            diffusion["diffusion"]
            diff_transformer["transformer"]
            diff_dist["dist"]
        end
        
        main --> multispeaker["multispeaker: true/false"]
        main --> dimensions["dim_in, hidden_dim, max_conv_dim"]
        main --> tokens["n_token, max_dur, style_dim"]
        
        main --> decoder
        decoder --> decoder_type
        decoder --> decoder_params
        
        main --> slm
        slm --> slm_model
        slm --> slm_params
        
        main --> diffusion
        diffusion --> diff_transformer
        diffusion --> diff_dist
    end
```

Key model parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `multispeaker` | Enable multi-speaker mode | false |
| `dim_in` | Input dimension | 64 |
| `hidden_dim` | Hidden dimension | 512 |
| `max_conv_dim` | Maximum convolution dimension | 512 |
| `n_token` | Number of phoneme tokens | 178 |
| `max_dur` | Maximum duration of a phoneme | 50 |
| `style_dim` | Style vector dimension | 128 |

Sources: [Configs/config.yml:33-83](), [README.md:62-62]()

#### Decoder Configuration

The decoder can be configured as either `istftnet` or `hifigan`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `decoder.type` | Decoder type | "istftnet" |
| `decoder.resblock_kernel_sizes` | Kernel sizes for residual blocks | [3,7,11] |
| `decoder.upsample_rates` | Upsampling rates | [10, 6] |
| `decoder.upsample_initial_channel` | Initial channels for upsampling | 512 |

Sources: [Configs/config.yml:49-57]()

#### SLM Configuration

Configure the Speech Language Model:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `slm.model` | Pretrained SLM model | "microsoft/wavlm-base-plus" |
| `slm.sr` | SLM sampling rate | 16000 |
| `slm.hidden` | SLM hidden dimension | 768 |
| `slm.nlayers` | Number of SLM layers | 13 |

Sources: [Configs/config.yml:60-65]()

#### Style Diffusion Configuration

Configure the style diffusion model:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `diffusion.embedding_mask_proba` | Embedding mask probability | 0.1 |
| `diffusion.transformer.num_layers` | Number of transformer layers | 3 |
| `diffusion.transformer.num_heads` | Number of attention heads | 8 |
| `diffusion.dist.sigma_data` | Sigma data value | 0.2 |
| `diffusion.dist.estimate_sigma_data` | Estimate sigma data from batch | true |

Sources: [Configs/config.yml:68-82]()

### Loss Parameters

The `loss_params` section controls loss weights and training stages:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lambda_mel` | Weight for mel reconstruction loss | 5.0 |
| `lambda_gen` | Weight for generator loss | 1.0 |
| `lambda_slm` | Weight for SLM feature matching loss | 1.0 |
| `lambda_mono` | Weight for monotonic alignment loss | 1.0 |
| `TMA_epoch` | TMA starting epoch (1st stage) | 50 |
| `lambda_F0` | Weight for F0 reconstruction loss | 1.0 |
| `lambda_sty` | Weight for style reconstruction loss | 1.0 |
| `diff_epoch` | Style diffusion starting epoch (2nd stage) | 20 |
| `joint_epoch` | Joint training starting epoch (2nd stage) | 50 |

Sources: [Configs/config.yml:84-102]()

### Optimizer Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lr` | General learning rate | 0.0001 |
| `bert_lr` | Learning rate for PLBERT | 0.00001 |
| `ft_lr` | Learning rate for acoustic modules | 0.00001 |

Sources: [Configs/config.yml:103-106]()

### SLM Adversarial Training Parameters

The `slmadv_params` section controls the SLM adversarial training:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `min_len` | Minimum length of samples | 400 |
| `max_len` | Maximum length of samples | 500 |
| `batch_percentage` | Batch size percentage to prevent OOM | 0.5 |
| `iter` | Update discriminator every N generator updates | 10 |
| `thresh` | Gradient norm threshold for scaling | 5 |
| `scale` | Gradient scaling factor | 0.01 |
| `sig` | Sigma for differentiable duration modeling | 1.5 |

Sources: [Configs/config.yml:108-116](), [README.md:64-64]()

## Configuration in the Training Pipeline

The configuration file is used in the training pipeline in the following way:

```mermaid
flowchart TD
    config["config.yml"]
    
    subgraph "First Stage Training"
        train_first["train_first.py"]
        first_stage["Model Checkpoint:
        epoch_1st_XXXXX.pth"]
    end
    
    subgraph "Second Stage Training"
        train_second["train_second.py"]
        second_stage["Model Checkpoint:
        epoch_2nd_XXXXX.pth"]
    end
    
    subgraph "Fine-tuning"
        config_ft["config_ft.yml"]
        train_finetune["train_finetune.py"]
        finetune_model["Fine-tuned Model"]
    end
    
    config --> train_first
    train_first --> first_stage
    
    config --> train_second
    first_stage --> train_second
    train_second --> second_stage
    
    config_ft --> train_finetune
    second_stage --> train_finetune
    train_finetune --> finetune_model
```

Sources: [README.md:46-54](), [README.md:77-87]()

## Configuration for Different Use Cases

### Single-Speaker Configuration

For training a single-speaker model (e.g., LJSpeech):

```yaml
log_dir: "Models/LJSpeech"
data_params:
  root_path: "/path/to/LJSpeech-1.1/wavs"
model_params:
  multispeaker: false
```

Sources: [Configs/config.yml:1-1](), [Configs/config.yml:22-22](), [Configs/config.yml:34-34]()

### Multi-Speaker Configuration

For training a multi-speaker model (e.g., LibriTTS):

```yaml
log_dir: "Models/LibriTTS"
data_params:
  root_path: "/path/to/LibriTTS/train-clean-460"
model_params:
  multispeaker: true
```

Sources: [README.md:62-62]()

### Fine-tuning Configuration

Key considerations for fine-tuning configuration:

```yaml
pretrained_model: "path/to/pretrained_model.pth"
second_stage_load_pretrained: true
load_only_params: false  # set to true if you don't want to load epoch numbers and optimizer parameters
epochs_1st: 0  # skip first stage training
epochs_2nd: 50  # fine-tuning epochs
```

The fine-tuning configuration file `config_ft.yml` typically uses fewer epochs and smaller learning rates.

Sources: [README.md:81-82](), [Configs/config.yml:7-12]()

## Common Configuration Issues and Solutions

### Memory-Related Issues

| Issue | Solution |
|-------|----------|
| Out of memory during training | Reduce `batch_size` or `max_len` |
| Out of memory after `joint_epoch` | Increase `joint_epoch` beyond `epochs_2nd` to skip SLM adversarial training |
| Out of memory during SLM adversarial training | Reduce `batch_percentage` in `slmadv_params` |

Sources: [README.md:64-64](), [README.md:73-74](), [README.md:93-93]()

### Training Issues

| Issue | Solution |
|-------|----------|
| Loss becomes NaN in first stage | Avoid using mixed precision; ensure batch size is > 16 |
| Loss becomes NaN in second stage | Try different batch sizes (recommended: 16) |
| Non-English dataset | Use a pre-trained [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) |

Sources: [README.md:73-75]()

### Inference Issues

| Issue | Solution |
|-------|----------|
| High-pitched background noise | Use more modern GPUs or CPU for inference |

Sources: [README.md:112-112]()

## Relationship to Other System Components

The configuration system directly influences all components of the StyleTTS 2 architecture:

```mermaid
graph TD
    config["Configuration System<br>config.yml"]
    
    subgraph "StyleTTS 2 Components"
        text["Text Processing"]
        encoder["Text Encoder"]
        plbert["PL-BERT"]
        diffusion["Style Diffusion"]
        duration["Duration Predictor"]
        f0["F0 Predictor"]
        decoder["Speech Decoder"]
        slm["SLM Discriminator"]
    end
    
    config --> text
    config --> encoder
    config --> plbert
    config --> diffusion
    config --> duration
    config --> f0
    config --> decoder
    config --> slm
    
    subgraph "Configuration Sections"
        model_params["model_params"]
        loss_params["loss_params"]
        optim_params["optimizer_params"]
        slmadv_params["slmadv_params"]
    end
    
    config --> model_params
    config --> loss_params
    config --> optim_params
    config --> slmadv_params
```

Sources: [Configs/config.yml:33-83](), [Configs/config.yml:84-102](), [Configs/config.yml:103-106](), [Configs/config.yml:108-116]()

---

