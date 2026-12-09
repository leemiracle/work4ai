<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 8 Model Architectures · fetched 2026-12-09 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_bs_mamba2_vocals.yaml](configs/config_bs_mamba2_vocals.yaml)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/mel_roformer_experiments.md](docs/mel_roformer_experiments.md)
- [docs/pretrained_models.md](docs/pretrained_models.md)
- [models/bs_mamba2_code/attend_mamba.py](models/bs_mamba2_code/attend_mamba.py)
- [models/bs_mamba2_code/bs_mamba2.py](models/bs_mamba2_code/bs_mamba2.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)

</details>



This page documents the model architecture ecosystem in the Music Source Separation Training repository. The system supports 16+ different model architectures through a unified factory pattern, allowing flexible model selection via configuration files. Each architecture implements a specific approach to the source separation problem, from transformer-based attention mechanisms to state-space models and vision-inspired segmentation networks.

## Model Factory System

All models are instantiated through the `get_model_from_config` function in [utils/settings.py:274-375](), which provides a centralized factory pattern for model creation.

**Model Factory Dispatch Flow**

```mermaid
flowchart TD
    LoadConfig["load_config()<br>utils/settings.py:242-271"] --> GetModel["get_model_from_config()<br>utils/settings.py:274-375"]
    
    GetModel --> CheckType{"model_type<br>from config"}
    
    CheckType -->|"mdx23c"| MDX["TFC_TDF_net<br>models/mdx23c_tfc_tdf_v3.py"]
    CheckType -->|"htdemucs"| HTD["get_model()<br>models/demucs4ht.py"]
    CheckType -->|"mel_band_roformer"| MBR["MelBandRoformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"bs_roformer"| BSR["BSRoformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"mel_band_conformer"| MBC["MelBandConformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"bs_conformer"| BSC["BSConformer<br>models/bs_roformer/__init__.py"]
    CheckType -->|"bs_mamba2"| Mamba["BSMamba2Model<br>models/bs_mamba2_code/bs_mamba2.py"]
    CheckType -->|"scnet"| SCN["SCNet<br>models/scnet/scnet.py"]
    CheckType -->|"scnet_tran"| SCT["SCNet_Tran<br>models/scnet/scnet_tran.py"]
    CheckType -->|"scnet_masked"| SCM["SCNet (masked)<br>models/scnet/scnet_masked.py"]
    CheckType -->|"apollo"| APL["BaseModel.apollo<br>models/look2hear/models"]
    CheckType -->|"bandit"| BND["MultiMaskMultiSourceBandSplitRNNSimple<br>models/bandit/core/model.py"]
    CheckType -->|"bandit_v2"| BNV["Bandit<br>models/bandit_v2/bandit.py"]
    CheckType -->|"segm_models"| SEG["Segm_Models_Net<br>models/segm_models.py"]
    CheckType -->|"torchseg"| TSG["Torchseg_Net<br>models/torchseg_models.py"]
    CheckType -->|"swin_upernet"| SWN["Swin_UperNet_Model<br>models/upernet_swin_transformers.py"]
    CheckType -->|"conformer"| CNF["ConformerMSS<br>models/conformer_model.py"]
```

The factory function reads a YAML configuration file, extracts the `model_type` parameter, and dynamically imports and instantiates the corresponding model class with configuration parameters.

Sources: [utils/settings.py:274-375](), [README.md:5-27]()

## Supported Model Architectures Overview

The repository implements 16+ model architectures organized into five categories:

| Category | Model Types | Key Characteristics |
|----------|-------------|---------------------|
| **Transformer-Based** | `bs_roformer`, `mel_band_roformer`, `bs_conformer`, `mel_band_conformer` | Band-split processing with attention mechanisms |
| **Hybrid Time-Frequency** | `htdemucs`, `apollo` | Combined time-domain and frequency-domain processing |
| **State-Space Models** | `bs_mamba2` | Mamba2 state-space model with bidirectional processing |
| **Vision-Inspired** | `mdx23c`, `segm_models`, `torchseg`, `swin_upernet` | CNN-based and segmentation architectures |
| **Specialized** | `scnet`, `scnet_tran`, `scnet_masked`, `bandit`, `bandit_v2` | Task-specific optimizations |

**Model Architecture Taxonomy**

```mermaid
flowchart TD
    Root["Model Architectures<br>16+ Implementations"]
    
    Root --> TF["Transformer-Based Models<br>4 variants"]
    Root --> HY["Hybrid Models<br>2 variants"]
    Root --> SS["State-Space Models<br>1 variant"]
    Root --> VI["Vision-Inspired Models<br>4 variants"]
    Root --> SP["Specialized Models<br>5+ variants"]
    
    TF --> TF1["BSRoformer<br>Fixed band splits"]
    TF --> TF2["MelBandRoformer<br>Mel-scale bands"]
    TF --> TF3["BSConformer<br>Conformer blocks"]
    TF --> TF4["MelBandConformer<br>Mel + Conformer"]
    
    HY --> HY1["HTDemucs4<br>Hybrid Transformer"]
    HY --> HY2["Apollo<br>Latest architecture"]
    
    SS --> SS1["BSMamba2Model<br>Bidirectional Mamba2"]
    
    VI --> VI1["TFC_TDF_net<br>MDX23C"]
    VI --> VI2["Segm_Models_Net<br>SMP encoders"]
    VI --> VI3["Torchseg_Net<br>Timm encoders"]
    VI --> VI4["Swin_UperNet_Model<br>Swin Transformer"]
    
    SP --> SP1["SCNet<br>Sparse compression"]
    SP --> SP2["SCNet_Tran<br>With transformer"]
    SP --> SP3["SCNet masked<br>Masked variant"]
    SP --> SP4["BandIt<br>Multi-band RNN"]
    SP --> SP5["BandIt v2<br>Improved version"]
```

Sources: [README.md:9-27](), [utils/settings.py:300-373]()

## Common Processing Pipeline

Most models follow a consistent time-frequency processing pipeline, though implementation details vary by architecture.

**Typical Forward Pass Pipeline**

```mermaid
flowchart TD
    Input["Raw Audio Input<br>shape: (batch, channels, time)"]
    
    Input --> STFT["torch.stft()<br>n_fft, hop_length, win_length"]
    STFT --> Complex["Complex Spectrogram<br>shape: (batch, channels, freq, time)"]
    
    Complex --> ModelProc["Model-Specific Processing"]
    
    subgraph ModelProc["Model-Specific Processing"]
        direction TB
        BandSplit["Band Splitting<br>(Roformer/Mamba2)"]
        Encoder["Encoder Blocks<br>(SCNet/MDX23C)"]
        Attention["Attention Layers<br>(Transformers)"]
        
        BandSplit -.-> Attention
        Encoder -.-> Attention
    end
    
    ModelProc --> MaskGen["Mask Generation<br>Complex-valued masks"]
    MaskGen --> Apply["Mask Application<br>complex_mask * stft_repr"]
    Apply --> ISTFT["torch.istft()<br>return_complex=False"]
    ISTFT --> Output["Separated Audio<br>shape: (batch, num_stems, channels, time)"]
```

The STFT parameters (`n_fft`, `hop_length`, `win_length`, `normalized`) are configurable in each model's YAML configuration file under the `audio` or `model` section.

**Key Differences Across Architectures:**

- **Roformer/Conformer models**: Use `BandSplit` module to partition frequency bins into bands before processing [models/bs_roformer/bs_roformer.py:273-304]()
- **Mamba2 model**: Uses `BandSplit` with `DEFAULT_FREQS_PER_BANDS` tuple [models/bs_mamba2_code/bs_mamba2.py:334-397]()
- **SCNet**: Applies sparse downsampling with different strides per frequency band [models/scnet/scnet.py:230-373]()
- **MDX23C**: Processes STFT directly without band splitting, using TFC-TDF blocks [models/mdx23c_tfc_tdf_v3.py:100-242]()
- **HTDemucs**: Uses both time-domain and frequency-domain branches with CrossTransformer [models/demucs4ht.py]()

Sources: [models/bs_roformer/bs_roformer.py:447-622](), [models/bs_mamba2_code/bs_mamba2.py:592-730](), [models/scnet/scnet.py:366-373]()

## Transformer-Based Models

The transformer-based model family includes four main variants that use attention mechanisms for source separation. All variants share a common architecture pattern: band splitting → hierarchical transformers → mask estimation.

### Band-Split RoFormer (BSRoformer)

The `BSRoformer` class [models/bs_roformer/bs_roformer.py:315-363]() implements fixed-band frequency splitting with Rotary Position Embeddings (RoPE).

**BSRoformer Architecture Flow**

```mermaid
flowchart TD
    Input["Audio Input<br>(batch, channels, time)"] --> STFT["torch.stft()"]
    STFT --> ViewReal["torch.view_as_real()<br>Convert complex to (real, imag)"]
    
    ViewReal --> Rearrange1["rearrange()<br>'b c f t p -> b t (f c p)'"]
    Rearrange1 --> BandSplit["BandSplit module<br>Split into DEFAULT_FREQS_PER_BANDS<br>~60 bands"]
    
    BandSplit --> Layers["Depth layers (configurable)"]
    
    subgraph Layers["Processing Layers"]
        direction LR
        TimeProc["Transformer (time)<br>with rotary_embed"]
        FreqProc["Transformer (freq)<br>with rotary_embed"]
        TimeProc --> FreqProc
    end
    
    Layers --> FinalNorm["RMSNorm"]
    FinalNorm --> MaskEst["MaskEstimator<br>Per-stem MLPs"]
    
    MaskEst --> Rearrange2["rearrange()<br>'b n t (f p) -> b n f t p'"]
    Rearrange2 --> ViewComplex["torch.view_as_complex()"]
    ViewComplex --> Multiply["Complex multiplication<br>mask * stft_repr"]
    Multiply --> ISTFT["torch.istft()"]
    ISTFT --> Output["Separated stems<br>(batch, num_stems, channels, time)"]
```

**Key Configuration Parameters** (from config files):

```yaml
model:
  dim: 384                      # Model dimension
  depth: 6                      # Number of transformer layers
  time_transformer_depth: 1     # Layers per time transformer
  freq_transformer_depth: 1     # Layers per frequency transformer
  dim_head: 64                  # Attention head dimension
  heads: 8                      # Number of attention heads
  attn_dropout: 0.1            # Attention dropout
  ff_dropout: 0.1              # Feedforward dropout
  flash_attn: true             # Use Flash Attention
  num_stems: 1                 # Number of output stems
```

The `DEFAULT_FREQS_PER_BANDS` tuple defines how many frequency bins belong to each band, progressively increasing from 2 bins per band at low frequencies to 128-129 bins at high frequencies.

Sources: [models/bs_roformer/bs_roformer.py:315-363](), [models/bs_roformer/bs_roformer.py:447-622](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

### Mel-Band RoFormer (MelBandRoformer)

The `MelBandRoformer` class [models/bs_roformer/mel_band_roformer.py:364-428]() uses mel-scale frequency bands computed via `librosa.filters.mel`.

**Key Differences from BSRoformer:**

| Component | BSRoformer | MelBandRoformer |
|-----------|------------|-----------------|
| Band calculation | Fixed `DEFAULT_FREQS_PER_BANDS` tuple | `librosa.filters.mel(num_bands=60)` |
| Band overlap | No overlap | Overlapping mel bands |
| Mask averaging | Direct application | Averaging for overlapped frequencies |
| Class location | `models/bs_roformer/bs_roformer.py` | `models/bs_roformer/mel_band_roformer.py` |

The mel-band approach provides better perceptual alignment since mel-scale approximates human frequency perception. Configuration parameters are similar to BSRoformer but add:

```yaml
model:
  num_bands: 60              # Number of mel bands
  dim_freqs_in: 1025         # STFT frequency dimension
  sample_rate: 44100         # Needed for mel filter bank
```

Sources: [models/bs_roformer/mel_band_roformer.py:364-428](), [models/bs_roformer/mel_band_roformer.py:480-668](), [docs/mel_roformer_experiments.md:1-21]()

### Conformer Models (BSConformer, MelBandConformer)

The Conformer variants (`BSConformer` and `MelBandConformer` in [models/bs_roformer/__init__.py]()) replace the transformer blocks with Conformer blocks, which combine convolution and attention for improved local and global modeling.

**Conformer Block Structure** differs from standard Transformer:
- Macaron-Net style feedforward layers (before and after attention)
- Depthwise separable convolutions for local context
- Multi-head self-attention with relative positional encoding
- GLU-based feedforward layers

The Conformer models use identical band-splitting strategies as their Roformer counterparts but substitute `Conformer` blocks for `Transformer` blocks in the processing pipeline.

There is also a standalone `ConformerMSS` class [models/conformer_model.py:361-368]() which wraps a `NeuralModel` core with STFT processing.

Sources: [models/bs_roformer/__init__.py](), [models/conformer_model.py](), [README.md:23]()

## State-Space Models

### BSMamba2 (BSMamba2Model)

The `BSMamba2Model` class [models/bs_mamba2_code/bs_mamba2.py:400-731]() implements band-split processing with Mamba2 state-space models instead of transformers. Mamba models provide efficient sequence modeling with linear complexity.

**BSMamba2 Module Type Selection**

```mermaid
flowchart TD
    Config["Config parameter:<br>module_type"] --> Choice{"module_type value"}
    
    Choice -->|"transformer"| Trans["Transformer blocks<br>Time + Freq dimensions<br>with RotaryEmbedding"]
    Choice -->|"mamba"| M1["MambaBlock with Mamba<br>Bidirectional processing"]
    Choice -->|"mamba2"| M2["MambaBlock with Mamba2<br>Bidirectional processing<br>expand=4"]
    Choice -->|"mamba2-roformer"| Hybrid["MambaBlock (time) +<br>Transformer (freq)<br>Hybrid approach"]
    
    Trans --> Layers["depth layers"]
    M1 --> Layers
    M2 --> Layers
    Hybrid --> Layers
    
    Layers --> Output["Final output"]
```

**Key Classes and Configuration:**

- `MambaBlock` [models/bs_mamba2_code/bs_mamba2.py:93-161](): Wraps Mamba/Mamba2 mixers with bidirectional processing
- `BandSplit` [models/bs_mamba2_code/bs_mamba2.py:264-284](): Same band-splitting as Roformer models
- `MaskEstimator` [models/bs_mamba2_code/bs_mamba2.py:306-331](): Per-band mask generation

Configuration parameters:
```yaml
model:
  dim: 256
  depth: 6                        # Number of processing layers
  module_type: mamba2             # transformer | mamba | mamba2 | mamba2-roformer
  mamba_gmlp: false              # Add GatedMLP after Mamba blocks
  time_module_depth: 1
  freq_module_depth: 1
  stft_n_fft: 2048
  stft_hop_length: 441
  num_stems: 1
```

The `forward` method [models/bs_mamba2_code/bs_mamba2.py:592-730]() computes both time-domain L1 loss and multi-resolution STFT loss during training, similar to Roformer models.

Sources: [models/bs_mamba2_code/bs_mamba2.py:400-731](), [configs/config_bs_mamba2_vocals.yaml:1-104]()

## Specialized Architectures

### SCNet Family (SCNet, SCNet_Tran, SCNet masked)

The SCNet family implements sparse compression with band-specific downsampling. The base `SCNet` class [models/scnet/scnet.py:230-373]() uses a U-Net style encoder-decoder with frequency-band-specific compression ratios.

**SCNet Architecture Components**

```mermaid
flowchart TD
    Input["STFT Input<br>(batch, channels*2, freq, time)"] --> SD["Sparse Downsample Layers"]
    
    subgraph SD["Encoder: Sparse Downsample"]
        SD1["SD Layer 0<br>band_SR[0], stride[0]=1<br>dims[0]=4"]
        SD2["SD Layer 1<br>band_SR[1], stride[1]=4<br>dims[1]=32"]
        SD3["SD Layer 2<br>band_SR[2], stride[2]=16<br>dims[2]=64"]
        SD4["SD Layer 3<br>dims[3]=128"]
        
        SD1 --> SD2 --> SD3 --> SD4
    end
    
    SD4 --> Bottleneck["TFGridNet Separation<br>Dual-Path RNN<br>num_dplayer=6"]
    
    subgraph SU["Decoder: Sparse Upsample + Fusion"]
        SU1["SU Layer 0<br>+ skip connection"]
        SU2["SU Layer 1<br>+ skip connection"]
        SU3["SU Layer 2<br>+ skip connection"]
        
        Bottleneck --> SU1 --> SU2 --> SU3
    end
    
    SU3 --> Output["Output masks<br>per source"]
```

**SCNet Variants:**

| Variant | Class | Key Feature | Location |
|---------|-------|-------------|----------|
| **SCNet** | `SCNet` | Base architecture with dual-path RNN | [models/scnet/scnet.py:230-373]() |
| **SCNet_Tran** | `SCNet_Tran` | Uses transformer instead of RNN in bottleneck | [models/scnet/scnet_tran.py]() |
| **SCNet masked** | `SCNet` (masked variant) | Masked convolutions for improved performance | [models/scnet/scnet_masked.py]() |

Configuration parameters define band compression:
```yaml
model:
  dims: [4, 32, 64, 128]           # Channel dimensions at each layer
  band_SR: [0.175, 0.392, 0.433]   # Band split ratios
  band_stride: [1, 4, 16]          # Compression stride per band
  band_kernel: [3, 4, 16]          # Kernel sizes
  num_dplayer: 6                   # Dual-path RNN layers
  nfft: 4096
  hop_size: 1024
```

The `band_SR` parameter defines frequency band boundaries, and `band_stride` controls compression: low frequencies (stride=1) preserve detail, high frequencies (stride=16) compress aggressively.

Sources: [models/scnet/scnet.py:230-373](), [configs/config_vocals_scnet.yaml:1-80](), [models/scnet/separation.py:86-113]()

### BandIt Models (BandIt, BandIt v2)

The BandIt architecture (`MultiMaskMultiSourceBandSplitRNNSimple` in [models/bandit/core/model.py]()) uses multi-band processing with RNN-based modeling. BandIt v2 (`Bandit` in [models/bandit_v2/bandit.py]()) provides an improved version.

Key features:
- Multi-band frequency splitting
- RNN (LSTM/GRU) for temporal modeling
- Multiple mask estimation heads for different sources
- Efficient processing for real-time applications

Sources: [models/bandit/core/model.py](), [models/bandit_v2/bandit.py](), [README.md:18]()

## Hybrid Models

### HTDemucs (HTDemucs4)

The `HTDemucs` model (accessed via `get_model()` in [models/demucs4ht.py]()) implements a hybrid architecture combining time-domain and frequency-domain processing with CrossTransformer attention.

**HTDemucs Hybrid Architecture:**

The model processes audio in both time and frequency domains simultaneously:
- **Time encoder/decoder**: Processes raw waveform directly
- **Frequency encoder/decoder**: Processes STFT representation
- **CrossTransformer**: Bridges time and frequency representations in the bottleneck

Configuration is loaded via `OmegaConf` (not standard YAML):
```python
config = OmegaConf.load(config_path)  # For htdemucs only
```

Key characteristics:
- Dual processing streams (time + frequency)
- CrossTransformer for cross-domain attention
- Pre-trained models available from Facebook Research
- Typically used for 4-stem or 6-stem separation

Sources: [models/demucs4ht.py](), [utils/settings.py:263-264](), [utils/settings.py:303-305]()

### Apollo

The `Apollo` model (accessed via `BaseModel.apollo()` in [models/look2hear/models]()) represents a recent architecture designed for audio restoration and source separation tasks.

Configuration example:
```python
model = BaseModel.apollo(**config.model)  # Factory method
```

Apollo is particularly suited for audio restoration tasks like MP3 artifact removal and quality enhancement.

Sources: [models/look2hear/models](), [utils/settings.py:351-353](), [docs/pretrained_models.md:33]()

## Vision-Inspired Models

These models treat spectrograms as 2D images and apply computer vision architectures.

### MDX23C (TFC_TDF_net)

The `TFC_TDF_net` class [models/mdx23c_tfc_tdf_v3.py:141-242]() implements the TFC-TDF v3 architecture from the SDX23 challenge.

**TFC-TDF Block Structure:**

```mermaid
flowchart TD
    Input["Spectrogram Input"] --> FirstConv["First convolution"]
    
    FirstConv --> Encoder["Encoder Branch"]
    subgraph Encoder
        E1["TFC_TDF block<br>TFC: 2D conv<br>TDF: Linear on freq"]
        E2["Downscale 2x"]
        E3["TFC_TDF block"]
        E4["Downscale 2x"]
        E1 --> E2 --> E3 --> E4
    end
    
    E4 --> Bottleneck["Bottleneck<br>TFC_TDF blocks"]
    
    Bottleneck --> Decoder["Decoder Branch"]
    subgraph Decoder
        D1["Upscale 2x"]
        D2["+ Skip connection"]
        D3["TFC_TDF block"]
        D4["Upscale 2x"]
        D5["+ Skip connection"]
        D6["TFC_TDF block"]
        D1 --> D2 --> D3 --> D4 --> D5 --> D6
    end
    
    D6 --> Final["Final conv"]
    Final --> Output["Separated masks"]
```

The `TFC` (Temporal Feature-wise Convolution) and `TDF` (Time-Domain Feedback) blocks are defined in [models/mdx23c_tfc_tdf_v3.py:100-138]().

Sources: [models/mdx23c_tfc_tdf_v3.py:100-242]()

### Segmentation Models (Segm_Models_Net, Torchseg_Net)

The `Segm_Models_Net` [models/segm_models.py:52-255]() and `Torchseg_Net` [models/torchseg_models.py:52-255]() classes wrap image segmentation architectures.

**Supported Encoders:**
- `Segm_Models_Net`: Uses `segmentation_models_pytorch` library with encoders like ResNet, EfficientNet, VGG, etc.
- `Torchseg_Net`: Uses `timm` library with 800+ encoder options

**Supported Decoders:**
- UNet
- UNet++
- FPN (Feature Pyramid Network)
- PSPNet
- DeepLabV3/DeepLabV3+
- MANet
- Linknet
- PAN (Pyramid Attention Network)

Processing flow:
1. Convert STFT to "image" format via `cac2cws()` function [models/segm_models.py:6-50]()
2. Apply encoder-decoder architecture
3. Convert back via `cws2cac()` function
4. Inverse STFT to audio

Sources: [models/segm_models.py:52-255](), [models/torchseg_models.py:52-255]()

### Swin Upernet (Swin_UperNet_Model)

The `Swin_UperNet_Model` class [models/upernet_swin_transformers.py]() uses Swin Transformer as the encoder with UperNet decoder, adapting vision transformers for audio separation.

Key features:
- Swin Transformer encoder (hierarchical vision transformer)
- UperNet decoder with multi-scale feature fusion
- Pre-trained on ImageNet, fine-tuned for audio

Sources: [models/upernet_swin_transformers.py](), [utils/settings.py:333-335]()

## Model Selection via Configuration

Models are selected via the `--model_type` argument in training/inference commands or the `model_type` parameter in configuration files. The factory function `get_model_from_config()` [utils/settings.py:274-375]() handles instantiation.

**Complete Model Type Reference:**

| Model Type Key | Class Name | Module Path |
|----------------|------------|-------------|
| `mdx23c` | `TFC_TDF_net` | `models/mdx23c_tfc_tdf_v3.py` |
| `htdemucs` | `get_model()` | `models/demucs4ht.py` |
| `segm_models` | `Segm_Models_Net` | `models/segm_models.py` |
| `torchseg` | `Torchseg_Net` | `models/torchseg_models.py` |
| `mel_band_roformer` | `MelBandRoformer` | `models/bs_roformer/__init__.py` |
| `bs_roformer` | `BSRoformer` | `models/bs_roformer/__init__.py` |
| `mel_band_conformer` | `MelBandConformer` | `models/bs_roformer/__init__.py` |
| `bs_conformer` | `BSConformer` | `models/bs_roformer/__init__.py` |
| `swin_upernet` | `Swin_UperNet_Model` | `models/upernet_swin_transformers.py` |
| `bandit` | `MultiMaskMultiSourceBandSplitRNNSimple` | `models/bandit/core/model.py` |
| `bandit_v2` | `Bandit` | `models/bandit_v2/bandit.py` |
| `scnet` | `SCNet` | `models/scnet/scnet.py` |
| `scnet_tran` | `SCNet_Tran` | `models/scnet/scnet_tran.py` |
| `scnet_masked` | `SCNet` | `models/scnet/scnet_masked.py` |
| `apollo` | `BaseModel.apollo()` | `models/look2hear/models` |
| `bs_mamba2` | `BSMamba2Model` | `models/bs_mamba2_code/bs_mamba2.py` |
| `conformer` | `ConformerMSS` | `models/conformer_model.py` |

Example usage:
```bash
python train.py --model_type mel_band_roformer --config_path configs/config.yaml
```

The configuration file must match the model type. Each model has specific required parameters in its config (see [Configuration System](#11)).

Sources: [utils/settings.py:274-375](), [README.md:9-27](), [README.md:32-53]()

## Performance Characteristics

Model performance varies by architecture, task, and dataset. The following metrics are from MUSDB18HQ test set evaluations.

**Multi-Stem Separation (4 stems: bass, drums, vocals, other):**

| Model | Average SDR | Config | Checkpoint |
|-------|-------------|--------|------------|
| SCNet XL IHF | 10.08 | [config](config_musdb18_scnet_xl_more_wide_v5.yaml) | [weights](model_scnet_ep_36_sdr_10.0891.ckpt) |
| SCNet XL | 9.80 | [config](config_musdb18_scnet_xl.yaml) | [weights](model_scnet_ep_54_sdr_9.8051.ckpt) |
| SCNet Large | 9.70 | [config](config_musdb18_scnet_large.yaml) | [weights](model_scnet_sdr_9.3244.ckpt) |
| BS Roformer | 9.65 | [config](config_bs_roformer_384_8_2_485100.yaml) | [weights](model_bs_roformer_ep_17_sdr_9.6568.ckpt) |
| SCNet Small | 9.03 | [config](config_musdb18_scnet.yaml) | [weights](scnet_checkpoint_musdb18.ckpt) |
| Mel-Band Roformer | 8.94* | [config](config_mel_384_8_4_485100_big_fft_4096_skip_connect.yaml) | Large file (3GB+) |
| BS Mamba2 | 8.82 | [config](config_bs_mamba2_vocals.yaml) | [weights](bs_mamba2_vocals.ckpt) |
| HTDemucs4 | 9.16 | [config](config_musdb18_htdemucs.yaml) | [weights](955717e8-8726e21a.th) |
| MDX23C | 7.15 | [config](config_musdb18_mdx23c.yaml) | [weights](model_mdx23c_ep_168_sdr_7.0207.ckpt) |

*Note: Large model, potentially undertrained

**Vocal Separation (2 stems: vocals, other):**

| Model | SDR vocals | Config | Checkpoint |
|-------|-----------|--------|------------|
| Mel-Band Roformer (KJ) | 10.98 | [config](config_vocals_mel_band_roformer_kj.yaml) | [weights](MelBandRoformer.ckpt) |
| BS Roformer (viperx) | 10.87 | [config](model_bs_roformer_ep_317_sdr_12.9755.yaml) | [weights](model_bs_roformer_ep_317_sdr_12.9755.ckpt) |
| MDX23C | 10.17 | [config](config_vocals_mdx23c.yaml) | [weights](model_vocals_mdx23c_sdr_10.17.ckpt) |
| Segm Models | 9.77 | [config](config_vocals_segm_models.yaml) | [weights](model_vocals_segm_models_sdr_9.77.ckpt) |
| Mel-Band Roformer (viperx) | 9.67 | [config](model_mel_band_roformer_ep_3005_sdr_11.4360.yaml) | [weights](model_mel_band_roformer_ep_3005_sdr_11.4360.ckpt) |
| BS Mamba2 | 8.82 | [config](config_bs_mamba2_vocals.yaml) | [weights](bs_mamba2_vocals.ckpt) |
| HTDemucs4 | 8.78 | [config](config_vocals_htdemucs.yaml) | [weights](model_vocals_htdemucs_sdr_8.78.ckpt) |

**Performance Factors:**

- **SDR (Signal-to-Distortion Ratio)**: Primary metric, higher is better
- **Model Size**: Ranges from ~80MB (HTDemucs) to 3GB+ (large Mel-Roformers)
- **Computational Requirements**: SCNet models are most efficient; transformer models require more memory
- **Training Data**: Models trained on larger/diverse datasets generally perform better
- **Task Specificity**: Vocal-specific models outperform multi-stem models on vocals

For complete pretrained model catalog, see [Pretrained Models](#8.6).

Sources: [docs/pretrained_models.md:7-73]()

## Model Configuration Parameters

Each model architecture has specific configuration parameters in YAML files:

```yaml
# Example for SCNet configuration
model:
  sources:
    - drums
    - bass
    - other
    - vocals
  audio_channels: 2
  dims: [4, 32, 64, 128]  # Network width at each layer
  nfft: 4096
  hop_size: 1024
  win_size: 4096
  normalized: True
  band_SR: [0.175, 0.392, 0.433]  # Band proportions
  band_stride: [1, 4, 16]  # Compression rates
  band_kernel: [3, 4, 16]  # Kernel sizes
  conv_depths: [3, 2, 1]   # Convolution depths
  compress: 4
  conv_kernel: 3
  num_dplayer: 6  # Dual-path layers
  expand: 1
```

Sources: [configs/config_musdb18_scnet.yaml:1-42]()

## Hyperparameter Impact on Mel Roformer

Experiments with Mel-Band Roformer show the impact of various hyperparameters on performance:

| Parameter | Impact on Performance |
|-----------|------------------------|
| Model Dimension | Higher dimensions (256-384) yield better performance (8.2-8.9 SDR vs 5.1-6.7 SDR for 64-128) |
| Depth | Deeper models (6-8 layers) outperform shallow ones (2-4 layers) |
| FFT Size | Larger FFT sizes (4096) generally provide better results than smaller ones (2048) |
| Skip Connections | Models with skip connections typically perform better |
| Chunk Size | Larger chunk sizes (352800-485100 samples) usually lead to better performance |

Sources: [docs/mel_roformer_experiments.md:7-19]()

## Common Model Components

Despite architectural differences, several components are shared across models:

1. **STFT Processing**: All models convert audio to time-frequency domain
2. **Multi-resolution STFT Loss**: Most models use this during training
3. **Skip Connections**: Nearly all models incorporate some form of skip connections
4. **Mask-based Separation**: Models generate masks to extract sources rather than predicting sources directly

Sources: [models/bs_roformer/bs_roformer.py:595-617](), [models/bs_roformer/mel_band_roformer.py:645-667](), [models/scnet/scnet.py:366-373]()

---

