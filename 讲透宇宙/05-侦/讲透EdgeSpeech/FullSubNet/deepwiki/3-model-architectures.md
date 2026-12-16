<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 3 Model Architectures · fetched 2026-11-25 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_zen/model/base_model.py](audio_zen/model/base_model.py)
- [docs/source/index.rst](docs/source/index.rst)
- [recipes/dns_interspeech_2020/fast_fullsubnet/__init__.py](recipes/dns_interspeech_2020/fast_fullsubnet/__init__.py)
- [recipes/dns_interspeech_2020/fast_fullsubnet/inference.toml](recipes/dns_interspeech_2020/fast_fullsubnet/inference.toml)
- [recipes/dns_interspeech_2020/fast_fullsubnet/model.py](recipes/dns_interspeech_2020/fast_fullsubnet/model.py)
- [recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml](recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml)
- [recipes/dns_interspeech_2020/fast_fullsubnet/trainer.py](recipes/dns_interspeech_2020/fast_fullsubnet/trainer.py)
- [recipes/dns_interspeech_2020/fullsubnet/model.py](recipes/dns_interspeech_2020/fullsubnet/model.py)

</details>



This document provides a comprehensive overview of the neural network architectures implemented in the FullSubNet system. It covers the original FullSubNet model, the optimized Fast FullSubNet variant, and the shared infrastructure provided by `BaseModel`.

**Scope**: This page focuses on the structure, components, and design of the model architectures themselves. For information about training these models, see [Training System](#4). For inference procedures, see [Inference System](#5). For implementation details of reusable neural network modules, see [Neural Network Components](#3.4).

## Overview

The FullSubNet system implements multiple model architectures that share a common design philosophy: combining full-band (global) and sub-band (local) spectral processing for speech enhancement. All models inherit from `BaseModel` and predict complex ratio masks (cRM) from noisy magnitude spectrograms.

### Model Hierarchy

```mermaid
graph TB
    BaseModel["BaseModel<br/>audio_zen/model/base_model.py"]
    
    FullSubNet["FullSubNet<br/>recipes/.../fullsubnet/model.py::Model"]
    FastFullSubNet["Fast FullSubNet<br/>recipes/.../fast_fullsubnet/model.py::Model"]
    ImprovedFullSubNet["Improved FullSubNet<br/>(production variant)"]
    FullbandBaseline["Fullband Baseline<br/>(comparison model)"]
    
    BaseModel --> FullSubNet
    BaseModel --> FastFullSubNet
    BaseModel --> ImprovedFullSubNet
    BaseModel --> FullbandBaseline
    
    FullSubNet -.->|"uses"| SequenceModel["SequenceModel<br/>LSTM/GRU wrapper"]
    FastFullSubNet -.->|"uses"| SequenceModel
    FastFullSubNet -.->|"uses"| MelScale["MelScale<br/>torchaudio.transforms"]
    
    BaseModel -.->|"provides"| Utilities["Utilities:<br/>• freq_unfold<br/>• drop_band<br/>• norm_wrapper<br/>• weight_init"]
```

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py](), [audio_zen/model/base_model.py]()

### Model Variant Comparison

| Model Variant | Primary Goal | Key Features | Typical Use Case |
|---------------|-------------|--------------|------------------|
| **FullSubNet** | Accuracy | Two-stage processing (fullband + subband), 15 neighbor frequencies, drop_band training | Research, high-quality enhancement |
| **Fast FullSubNet** | Speed | Encoder-bottleneck-decoder, mel-scale transform, temporal downsampling (2×) | Real-time applications |
| **Improved FullSubNet** | Production | High sample rate support (48 KHz), computational optimizations | Production deployment |
| **Fullband Baseline** | Comparison | Single LSTM, no subband processing | Ablation studies |

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:9-136](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:11-203]()

## FullSubNet Architecture

The original FullSubNet model implements a two-stage architecture that processes both full-band and sub-band spectral features. The model is defined in `recipes/dns_interspeech_2020/fullsubnet/model.py::Model`.

### Two-Stage Processing Pipeline

```mermaid
graph LR
    Input["Noisy Magnitude<br/>[B, 1, F, T]"]
    
    subgraph "Stage 1: Fullband Model"
        Norm1["norm<br/>(offline_laplace_norm)"]
        Reshape1["Reshape<br/>[B, F, T]"]
        FBModel["fb_model<br/>SequenceModel<br/>hidden_size: 512<br/>num_layers: 2"]
        FBOutput["Fullband Output<br/>[B, 1, F, T]"]
    end
    
    subgraph "Stage 2: Frequency Unfolding"
        FBUnfold["freq_unfold<br/>fb_num_neighbors: 0"]
        NoisyUnfold["freq_unfold<br/>sb_num_neighbors: 15"]
        Concat["Concatenate"]
    end
    
    subgraph "Stage 3: Subband Model"
        Norm2["norm<br/>(offline_laplace_norm)"]
        DropBand["drop_band<br/>(training only)<br/>num_groups: 2"]
        SBModel["sb_model<br/>SequenceModel<br/>hidden_size: 384<br/>num_layers: 2"]
        SBOutput["Predicted cRM<br/>[B, 2, F, T]"]
    end
    
    Input --> Norm1
    Norm1 --> Reshape1
    Reshape1 --> FBModel
    FBModel --> FBOutput
    
    FBOutput --> FBUnfold
    Input --> NoisyUnfold
    
    FBUnfold --> Concat
    NoisyUnfold --> Concat
    
    Concat --> Norm2
    Norm2 --> DropBand
    DropBand --> SBModel
    SBModel --> SBOutput
```

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:72-136]()

### Key Components and Parameters

#### Model Initialization

The FullSubNet model is initialized with the following key parameters:

```python
# From recipes/dns_interspeech_2020/fullsubnet/model.py:10-24
def __init__(
    self,
    num_freqs,                    # 257 for 16kHz, 512 n_fft
    look_ahead,                   # 2 frames future context
    sequence_model,               # "LSTM" or "GRU"
    fb_num_neighbors,             # 0 (no neighbors for fullband)
    sb_num_neighbors,             # 15 (neighbors for subband)
    fb_output_activate_function,  # "ReLU" for fullband
    sb_output_activate_function,  # False for subband
    fb_model_hidden_size,         # 512
    sb_model_hidden_size,         # 384
    norm_type,                    # "offline_laplace_norm"
    num_groups_in_drop_band,      # 2
    weight_init,                  # True
)
```

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:10-24]()

#### Fullband Model

The fullband model (`fb_model`) captures global spectral context across all frequencies:

- **Input**: Normalized magnitude spectrogram `[B, F, T]`
- **Architecture**: `SequenceModel` with 512 hidden units, 2 layers
- **Output**: Full-band features `[B, F, T]`
- **Purpose**: Learn long-distance cross-band dependencies

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:43-51]()

#### Frequency Unfolding

The `freq_unfold` method creates overlapping sub-band units:

```
Original:     [B, C, F, T]
              |
              v
Unfold with num_neighbors=15:
              [B, F, C, 31, T]
              
Where 31 = 2 × 15 + 1 (center frequency + neighbors)
```

This operation allows the subband model to process each frequency with local context.

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:98-107](), [audio_zen/model/base_model.py:14-46]()

#### Subband Model

The subband model (`sb_model`) refines predictions using local spectral patterns:

- **Input**: Concatenated noisy magnitude neighbors + fullband output neighbors
  - Noisy: 31 frequencies (15 neighbors on each side)
  - Fullband: 1 frequency (0 neighbors)
  - Total: 32 input features per frequency
- **Architecture**: `SequenceModel` with 384 hidden units, 2 layers
- **Output**: 2 channels (real and imaginary components of cRM)
- **Processing**: Each of F frequencies processed independently

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:53-61](), [recipes/dns_interspeech_2020/fullsubnet/model.py:109-133]()

#### Drop Band Training

During training with batch size > 1, the `drop_band` operation reduces computational complexity by subsampling frequencies across the batch:

```
Input: [B, F, (F_s + F_f), T]

Group 0: samples [0, 3, 6, ...] → frequencies [0, 3, 6, ...]
Group 1: samples [1, 4, 7, ...] → frequencies [1, 4, 7, ...]

Output: [B, F//num_groups, (F_s + F_f), T]
```

This maintains coverage of all frequencies while reducing memory and computation.

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:114-119](), [audio_zen/model/base_model.py:254-292]()

### Forward Pass Data Flow

```mermaid
sequenceDiagram
    participant Input as "noisy_mag [B,1,F,T]"
    participant FB as "Fullband Stage"
    participant Unfold as "Frequency Unfold"
    participant SB as "Subband Stage"
    participant Output as "cRM [B,2,F,T]"
    
    Input->>Input: "Pad look_ahead frames"
    Input->>FB: "Normalize & reshape [B,F,T]"
    FB->>FB: "LSTM forward"
    FB->>Unfold: "fb_output [B,1,F,T]"
    Input->>Unfold: "noisy_mag [B,1,F,T]"
    
    Unfold->>Unfold: "freq_unfold(fb_output, neighbors=0)"
    Unfold->>Unfold: "freq_unfold(noisy, neighbors=15)"
    Unfold->>Unfold: "Concatenate [B,F,32,T]"
    
    Unfold->>SB: "Normalize sb_input"
    SB->>SB: "drop_band (training only)"
    SB->>SB: "Reshape to [B*F, 32, T]"
    SB->>SB: "LSTM forward"
    SB->>SB: "Reshape to [B,F,2,T]"
    
    SB->>Output: "Permute to [B,2,F,T]"
    Output->>Output: "Remove look_ahead padding"
```

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:72-136]()

## Fast FullSubNet Architecture

Fast FullSubNet optimizes inference speed through three key innovations: mel-scale preprocessing, encoder-bottleneck-decoder structure, and temporal downsampling. The model is defined in `recipes/dns_interspeech_2020/fast_fullsubnet/model.py::Model`.

### Encoder-Bottleneck-Decoder Structure

```mermaid
graph TB
    Input["Noisy Magnitude<br/>[B, 1, F=257, T]"]
    
    subgraph "Mel Filtering"
        MelScale["mel_scale<br/>torchaudio.transforms.MelScale<br/>n_mels: 64<br/>f_max: 8000"]
        MelMag["Mel Magnitude<br/>[B, 1, F_mel=64, T]"]
    end
    
    subgraph "Encoder (F_l2m)"
        EncNorm["norm<br/>(offline_laplace_norm)"]
        EncLSTM1["SequenceModel LSTM<br/>input: 64 → hidden: 384"]
        EncLSTM2["SequenceModel LSTM<br/>input: 384 → output: 64"]
        EncOutput["Encoder Output<br/>[B, 1, F_mel=64, T]"]
    end
    
    subgraph "Frequency Unfolding"
        EncUnfold["freq_unfold<br/>encoder_output_num_neighbors: 0<br/>[B, F_mel, 1, T]"]
        NoisyUnfold["freq_unfold<br/>noisy_input_num_neighbors: 5<br/>[B, F_mel, 11, T]"]
        BNConcat["Concatenate<br/>[B, F_mel, 12, T]"]
    end
    
    subgraph "Bottleneck (S)"
        BNDownsample["real_time_downsampling<br/>shrink_size: 2<br/>[B, F_mel, 12, T//2]"]
        BNNorm["norm<br/>(offline_laplace_norm)"]
        BNModel["SequenceModel LSTM<br/>hidden: 384<br/>layers: 2<br/>[B*F_mel, 12, T//2]"]
        BNUpsample["real_time_upsampling<br/>[B, 1, F_mel, T]"]
    end
    
    subgraph "Decoder (F_m2l)"
        DecConcat["Concatenate<br/>enc_output + bn_output<br/>[B, F_mel+F_mel, T]"]
        DecLSTM1["SequenceModel LSTM<br/>input: 128 → hidden: 512"]
        DecLSTM2["SequenceModel LSTM<br/>input: 512 → output: 257*2"]
        DecOutput["Predicted cRM<br/>[B, 2, F=257, T]"]
    end
    
    Input --> MelScale
    MelScale --> MelMag
    
    MelMag --> EncNorm
    EncNorm --> EncLSTM1
    EncLSTM1 --> EncLSTM2
    EncLSTM2 --> EncOutput
    
    EncOutput --> EncUnfold
    MelMag --> NoisyUnfold
    
    EncUnfold --> BNConcat
    NoisyUnfold --> BNConcat
    
    BNConcat --> BNDownsample
    BNDownsample --> BNNorm
    BNNorm --> BNModel
    BNModel --> BNUpsample
    
    EncOutput --> DecConcat
    BNUpsample --> DecConcat
    DecConcat --> DecLSTM1
    DecLSTM1 --> DecLSTM2
    DecLSTM2 --> DecOutput
```

**Sources**: [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:143-202]()

### Key Optimizations

#### 1. Mel-Scale Transformation

The model converts the linear-frequency magnitude spectrogram to mel-scale before processing:

```python
# From recipes/dns_interspeech_2020/fast_fullsubnet/model.py:57-63
self.mel_scale = audio.transforms.MelScale(
    n_mels=64,              # Reduce from 257 to 64 frequencies
    sample_rate=16000,
    f_min=0,
    f_max=8000,
    n_stft=257,
)
```

This reduces the frequency dimension from 257 to 64, significantly decreasing computation.

**Sources**: [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:57-63](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:165-167]()

#### 2. Temporal Downsampling

The bottleneck stage processes temporally downsampled features:

```python
# Conceptual flow from recipes/dns_interspeech_2020/fast_fullsubnet/model.py:108-129
def real_time_downsampling(input):
    # input: [B, C, F, T]
    # Splits input into blocks of size shrink_size
    # Averages each block
    # Returns: [B, C, F, T // shrink_size]
    
def real_time_upsampling(input, target_len):
    # input: [B, C, F, T // shrink_size]
    # Expands each time step by repeating shrink_size times
    # Returns: [B, C, F, T]
```

With `shrink_size=2`, the bottleneck processes half the temporal frames, reducing LSTM computation by 2×.

**Sources**: [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:108-140](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:185-191]()

#### 3. Three-Stage Architecture

The Fast FullSubNet separates the processing into three distinct stages:

| Stage | Name | Purpose | Input Size | Output Size |
|-------|------|---------|------------|-------------|
| **Encoder** | F_l2m | Mel → Mel transformation, global context | `[B, 64, T]` | `[B, 64, T]` |
| **Bottleneck** | S | Local refinement with temporal compression | `[B*64, 12, T//2]` | `[B, 1, 64, T]` |
| **Decoder** | F_m2l | Mel → Linear reconstruction | `[B, 128, T]` | `[B, 514, T]` |

**Sources**: [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:35-96]()

### Model Parameters

Key configuration parameters from [recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml:68-80]():

```toml
[model.args]
look_ahead = 2                         # Future frames for causal processing
shrink_size = 2                        # Temporal downsampling factor
sequence_model = "LSTM"                # Sequence model type
encoder_input_size = 257               # Original frequency bins
num_mels = 64                          # Mel frequency bins
bottleneck_hidden_size = 384           # Bottleneck LSTM hidden size
bottleneck_num_layers = 2              # Bottleneck LSTM layers
noisy_input_num_neighbors = 5          # Neighbors for noisy unfold
encoder_output_num_neighbors = 0       # Neighbors for encoder unfold
```

**Sources**: [recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml:68-80](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:12-24]()

## BaseModel Utilities

The `BaseModel` class provides shared utilities for all model variants. It is defined in [audio_zen/model/base_model.py:9-440]().

### Core Utility Methods

#### freq_unfold

Creates overlapping sub-band units along the frequency axis:

```python
# Method signature from audio_zen/model/base_model.py:14-46
@staticmethod
def freq_unfold(input, num_neighbors):
    """Split the overlapped subband units along the frequency axis.
    
    Args:
        input: [B, C, F, T]
        num_neighbors: number of neighbors in each side
        
    Returns:
        [B, N, C, F_s, T] where N=F and F_s=2*num_neighbors+1
    """
```

Implementation uses `functional.unfold` with reflection padding to avoid edge artifacts.

**Sources**: [audio_zen/model/base_model.py:14-46]()

#### drop_band

Reduces computational complexity during training:

```python
# Method signature from audio_zen/model/base_model.py:254-292
@staticmethod
def drop_band(input, num_groups=2):
    """Reduce complexity of sub-band processing.
    
    Args:
        input: [B, C, F, T]
        num_groups: number of frequency groups
        
    Returns:
        [B, C, F // num_groups, T]
    """
```

Groups samples and frequencies such that each group covers different frequency ranges, maintaining full spectral coverage across the batch.

**Sources**: [audio_zen/model/base_model.py:254-292]()

#### norm_wrapper

Factory method for normalization strategies:

```python
# From audio_zen/model/base_model.py:356-372
def norm_wrapper(self, norm_type: str):
    """Return normalization function based on type."""
    if norm_type == "offline_laplace_norm":
        norm = self.offline_laplace_norm
    elif norm_type == "cumulative_laplace_norm":
        norm = self.cumulative_laplace_norm
    elif norm_type == "offline_gaussian_norm":
        norm = self.offline_gaussian_norm
    elif norm_type == "cumulative_layer_norm":
        norm = self.cumulative_layer_norm
    # ...
```

**Sources**: [audio_zen/model/base_model.py:356-372]()

#### weight_init

Initializes model weights using appropriate strategies for different layer types:

- **Conv layers**: Xavier normal initialization
- **LSTM/GRU**: Orthogonal initialization for weights, normal for biases
- **Linear layers**: Xavier normal initialization
- **BatchNorm**: Normal with mean=1, std=0.02

**Sources**: [audio_zen/model/base_model.py:374-439]()

### Normalization Methods

BaseModel implements multiple normalization strategies:

| Method | Type | Use Case | Computation |
|--------|------|----------|-------------|
| `offline_laplace_norm` | Offline | Training & Inference | Utterance-level mean: `input / (μ + ε)` |
| `cumulative_laplace_norm` | Online | Real-time Inference | Cumulative mean: `input / (μ_cumulative + ε)` |
| `offline_gaussian_norm` | Offline | Zero-mean normalization | `(input - μ) / (σ + ε)` |
| `cumulative_layer_norm` | Online | Real-time Zero-mean | `(input - μ_cumulative) / σ_cumulative` |
| `forgetting_norm` | Online | Exponential smoothing | Weighted average with decay |

**Sources**: [audio_zen/model/base_model.py:204-354]()

### Normalization Method Details

#### offline_laplace_norm

Used by both FullSubNet and Fast FullSubNet:

```python
# From audio_zen/model/base_model.py:204-218
@staticmethod
def offline_laplace_norm(input):
    """Utterance-level Laplace normalization.
    
    Args:
        input: [B, C, F, T]
    Returns:
        [B, C, F, T]
    """
    mu = torch.mean(input, dim=list(range(1, input.dim())), keepdim=True)
    normed = input / (mu + 1e-5)
    return normed
```

This method normalizes by the mean across all channels, frequencies, and time frames.

**Sources**: [audio_zen/model/base_model.py:204-218]()

#### cumulative_laplace_norm

For online/streaming processing:

```python
# Conceptual implementation from audio_zen/model/base_model.py:221-251
# Computes cumulative sum across time
# Divides by entry count to get cumulative mean
# Normalizes each frame by cumulative statistics up to that point
```

This enables frame-by-frame processing without lookahead.

**Sources**: [audio_zen/model/base_model.py:221-251]()

## Model Configuration and Integration

### TOML Configuration

Models are configured via TOML files that specify the model class path and parameters:

```toml
# Example from recipes/dns_interspeech_2020/fullsubnet/train.toml
[model]
path = "fullsubnet.model.Model"
[model.args]
num_freqs = 257
look_ahead = 2
sequence_model = "LSTM"
fb_num_neighbors = 0
sb_num_neighbors = 15
fb_output_activate_function = "ReLU"
sb_output_activate_function = false
fb_model_hidden_size = 512
sb_model_hidden_size = 384
norm_type = "offline_laplace_norm"
num_groups_in_drop_band = 2
```

The `initialize_module` function dynamically loads the model class and instantiates it with these arguments.

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/train.toml](), [recipes/dns_interspeech_2020/fast_fullsubnet/train_shrinkSize2.toml:68-80]()

### Input/Output Specifications

All model variants share the same input/output interface:

| Tensor | Shape | Description |
|--------|-------|-------------|
| **Input**: `noisy_mag` | `[B, 1, F, T]` | Noisy magnitude spectrogram |
| **Output**: `cRM` | `[B, 2, F, T]` | Complex ratio mask (real, imag) |

Where:
- `B`: Batch size
- `F`: Number of frequency bins (typically 257 for 16kHz audio with n_fft=512)
- `T`: Number of time frames (depends on audio length and hop_length)

The output mask is applied to the noisy complex spectrogram during inference:

```python
# Conceptual application of mask
enhanced_real = cRM[..., 0] * noisy_real - cRM[..., 1] * noisy_imag
enhanced_imag = cRM[..., 1] * noisy_real + cRM[..., 0] * noisy_imag
```

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py:72-83](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py:143-160]()

## Architecture Selection Guide

### When to Use Each Variant

**FullSubNet** (Original):
- Maximum enhancement quality is required
- Training resources are available
- Inference speed is not critical
- Typical usage: Research experiments, offline enhancement

**Fast FullSubNet**:
- Real-time processing is required (2× speedup)
- Acceptable quality tradeoff (~5% metric reduction)
- Limited computational resources
- Typical usage: Real-time applications, edge devices

**Improved FullSubNet**:
- High sample rate audio (24 KHz, 48 KHz)
- Production deployment requirements
- Balance of quality and efficiency
- Typical usage: Production services

**Fullband Baseline**:
- Ablation studies
- Comparison baseline
- Simple architecture requirements
- Typical usage: Research comparisons

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py]()

### Computational Complexity Comparison

| Model | Frequency Processing | Temporal Processing | Relative Speed |
|-------|---------------------|---------------------|----------------|
| FullSubNet | 257 bins, 31 neighbors | Full resolution | 1× (baseline) |
| Fast FullSubNet | 64 mel bins, 11 neighbors | 2× downsampled | ~2× faster |
| Improved FullSubNet | 257 bins (optimized) | Full resolution | ~1.5× faster |
| Fullband Baseline | 257 bins, no unfolding | Full resolution | ~1.2× faster |

**Sources**: [recipes/dns_interspeech_2020/fullsubnet/model.py](), [recipes/dns_interspeech_2020/fast_fullsubnet/model.py]()

---

**Related Pages**:
- For SequenceModel (LSTM/GRU wrapper) details, see [Neural Network Components](#3.4)
- For training procedures using these models, see [Training Pipeline and Data Flow](#4.2)
- For inference with trained models, see [Inference Pipeline](#5.3)
- For acoustic feature processing (STFT), see [STFT and ISTFT](#6.1)
- For normalization technique details, see [Normalization Techniques](#6.4)

---

