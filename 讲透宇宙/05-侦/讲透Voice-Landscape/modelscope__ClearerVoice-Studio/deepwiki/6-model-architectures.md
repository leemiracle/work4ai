<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 6 Model Architectures · fetched 2026-12-09 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearvoice/clearvoice/__init__.py](clearvoice/clearvoice/__init__.py)
- [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml](clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml)
- [clearvoice/clearvoice/models/frcrn_se/frcrn.py](clearvoice/clearvoice/models/frcrn_se/frcrn.py)
- [clearvoice/samples/speech2_short.wav](clearvoice/samples/speech2_short.wav)
- [train/target_speaker_extraction/networks.py](train/target_speaker_extraction/networks.py)

</details>



This document provides a comprehensive overview of the neural network architectures used throughout ClearerVoice-Studio. It covers the model families, their implementation patterns, and how they integrate into the unified inference and training platforms.

For detailed information about core speech processing models like FRCRN and MossFormer2, see [Core Speech Processing Models](#6.1). For specialized target speaker extraction architectures, see [Target Speaker Extraction Models](#6.2). For audio processing components like STFT implementations, see [Audio Processing Components](#6.3).

## Model Architecture Overview

ClearerVoice-Studio implements a hierarchical model architecture system supporting four main speech processing tasks: speech enhancement, speech separation, speech super-resolution, and target speaker extraction. The system uses a wrapper-based design pattern that allows unified access to diverse model architectures through common interfaces.

### Model Taxonomy

```mermaid
graph TB
    subgraph "ClearerVoice-Studio Model Architectures"
        CORE["Core Models"]
        TSE["Target Speaker Extraction"]
        AUDIO["Audio Processing"]
    end
    
    subgraph "Core Speech Models"
        FRCRN["FRCRN Family"]
        MOSS["MossFormer2 Family"]
        GAN["MossFormerGAN"]
    end
    
    subgraph "FRCRN Variants"
        FRCRN_16K["FRCRN_SE_16K"]
        DCCRN["DCCRN"]
        WRAPPER_SA["FRCRN_Wrapper_StandAlone"]
    end
    
    subgraph "MossFormer2 Variants"
        MOSS_SE["MossFormer2_SE_48K"]
        MOSS_SS["MossFormer2_SS_16K"]
        MOSS_SR["MossFormer2_SR_48K"]
    end
    
    subgraph "TSE Architectures"
        AV_MOSS["av_mossformer2"]
        AV_CONV["av_convtasnet"]
        AV_DPRNN["av_dprnn"]
        AV_GRID["av_tfgridnet"]
        SPEX["SpEx-plus"]
        SEG["seg"]
        NEURO["neuroheed"]
    end
    
    CORE --> FRCRN
    CORE --> MOSS
    CORE --> GAN
    
    FRCRN --> FRCRN_16K
    FRCRN --> DCCRN
    FRCRN --> WRAPPER_SA
    
    MOSS --> MOSS_SE
    MOSS --> MOSS_SS
    MOSS --> MOSS_SR
    
    TSE --> AV_MOSS
    TSE --> AV_CONV
    TSE --> AV_DPRNN
    TSE --> AV_GRID
    TSE --> SPEX
    TSE --> SEG
    TSE --> NEURO
```

**Sources:** [clearvoice/clearvoice/__init__.py:28-32](), [train/target_speaker_extraction/networks.py:14-44]()

## FRCRN Model Architecture

The FRCRN (Frequency Recurrent Convolutional Recurrent Network) family forms the foundation for 16kHz speech enhancement. Built upon the DCCRN architecture, FRCRN uses an enhanced UNet design with complex number processing.

### FRCRN Component Structure

```mermaid
graph TB
    subgraph "FRCRN_SE_16K"
        INPUT["Audio Input"]
        DCCRN_MODEL["DCCRN"]
        OUTPUT["Enhanced Audio"]
    end
    
    subgraph "DCCRN Architecture"
        STFT["ConvSTFT"]
        UNET1["UNet (Primary)"]
        UNET2["UNet (Secondary)"]
        ISTFT["ConviSTFT"]
        MASK["apply_mask"]
    end
    
    subgraph "Processing Flow"
        COMPLEX["Complex Spectrogram"]
        SPLIT["Real/Imaginary Split"]
        MASK1["cmp_mask1 (tanh)"]
        MASK2["cmp_mask2 (combined)"]
        APPLY["Mask Application"]
    end
    
    INPUT --> DCCRN_MODEL
    DCCRN_MODEL --> OUTPUT
    
    DCCRN_MODEL --> STFT
    STFT --> COMPLEX
    COMPLEX --> SPLIT
    SPLIT --> UNET1
    UNET1 --> MASK1
    MASK1 --> UNET2
    UNET2 --> MASK2
    MASK2 --> APPLY
    APPLY --> ISTFT
    ISTFT --> OUTPUT
```

**Sources:** [clearvoice/clearvoice/models/frcrn_se/frcrn.py:88-289]()

The `DCCRN` class implements the core architecture with the following key components:

| Component | Class/Method | Purpose |
|-----------|--------------|---------|
| STFT Transform | `ConvSTFT` | Convert time-domain to frequency-domain |
| Primary UNet | `self.unet` | First-stage mask estimation |
| Secondary UNet | `self.unet2` | Refined mask estimation |
| Mask Application | `apply_mask()` | Complex multiplication for enhancement |
| Inverse STFT | `ConviSTFT` | Convert back to time-domain |

**Sources:** [clearvoice/clearvoice/models/frcrn_se/frcrn.py:117-123](), [clearvoice/clearvoice/models/frcrn_se/frcrn.py:240-263]()

## Target Speaker Extraction Network Wrapper

The TSE system uses a sophisticated wrapper pattern that dynamically loads different backbone architectures based on configuration. The `network_wrapper` class serves as the central orchestrator for all TSE models.

### TSE Architecture Selection Pattern

```mermaid
graph TD
    subgraph "network_wrapper"
        INIT["__init__(args)"]
        BACKBONE["args.network_audio.backbone"]
        FORWARD["forward(mixture, ref)"]
    end
    
    subgraph "Audio-Only Models"
        SEG_MODEL["seg"]
        NEURO_MODEL["neuroheed"] 
        SPEX_MODEL["SpEx_plus"]
    end
    
    subgraph "Audio-Visual Models"
        AV_CONV["av_convtasnet"]
        AV_DPRNN["av_dprnn"]
        AV_GRID["av_tfgridnet"]
        AV_MOSS["av_mossformer2"]
        AV_ISAM["av_tfgridnet_isam"]
    end
    
    subgraph "Visual Frontend"
        REF_ENCODER["ref_encoder"]
        RESNET["resnet18"]
        BLAZE["blazenet64"]
    end
    
    INIT --> BACKBONE
    BACKBONE --> SEG_MODEL
    BACKBONE --> NEURO_MODEL  
    BACKBONE --> SPEX_MODEL
    BACKBONE --> AV_CONV
    BACKBONE --> AV_DPRNN
    BACKBONE --> AV_GRID
    BACKBONE --> AV_MOSS
    BACKBONE --> AV_ISAM
    
    AV_CONV --> REF_ENCODER
    AV_DPRNN --> REF_ENCODER
    AV_GRID --> REF_ENCODER
    AV_MOSS --> REF_ENCODER
    AV_ISAM --> REF_ENCODER
    
    REF_ENCODER --> RESNET
    REF_ENCODER --> BLAZE
```

**Sources:** [train/target_speaker_extraction/networks.py:8-57]()

The wrapper implements different forward pass logic based on the selected backbone:

| Backbone Type | Input Processing | Reference Encoding |
|---------------|------------------|-------------------|
| `seg`, `neuroheed` | Direct audio processing | Gesture/neural steering |
| `SpEx_plus` | Multi-output prediction | Speaker embedding |
| Audio-Visual models | Visual reference encoding | Lip feature extraction |

**Sources:** [train/target_speaker_extraction/networks.py:59-89]()

## Model Instantiation and Configuration

The system uses a unified configuration approach where model parameters are specified through YAML files and instantiated through wrapper classes. This design allows consistent parameter management across different model architectures.

### Configuration Structure Example

The `MossFormer2_SS_16K` configuration demonstrates the standard parameter structure:

```yaml
network: "MossFormer2_SS_16K"
sampling_rate: 16000
num_spks: 2
encoder_kernel_size: 16
encoder_embedding_dim: 512
mossformer_sequence_dim: 512
num_mossformer_layer: 24
```

**Sources:** [clearvoice/clearvoice/config/inference/MossFormer2_SS_16K.yaml:6-21]()

### ClearVoice Model Loading Pattern

```mermaid
graph LR
    subgraph "ClearVoice Class"
        INIT["__init__(task, model_names)"]
        WRAPPER["network_wrapper()"]
        MODELS["self.models[]"]
    end
    
    subgraph "Supported Models"
        FRCRN_SE["FRCRN_SE_16K"]
        MOSS_SE["MossFormer2_SE_48K"] 
        MOSS_GAN["MossFormerGAN_SE_16K"]
        MOSS_SS["MossFormer2_SS_16K"]
        AV_TSE["AV_MossFormer2_TSE_16K"]
    end
    
    subgraph "Processing Modes"
        IO_MODE["call_io_mode()"]
        T2T_MODE["call_t2t_mode()"]
        DECODE["decode_data()"]
        PROCESS["process()"]
    end
    
    INIT --> WRAPPER
    WRAPPER --> FRCRN_SE
    WRAPPER --> MOSS_SE
    WRAPPER --> MOSS_GAN
    WRAPPER --> MOSS_SS
    WRAPPER --> AV_TSE
    
    MODELS --> IO_MODE
    MODELS --> T2T_MODE
    T2T_MODE --> DECODE
    IO_MODE --> PROCESS
```

**Sources:** [clearvoice/clearvoice/__init__.py:16-43](), [clearvoice/clearvoice/__init__.py:52-72]()

## Model Parameter Management

The FRCRN architecture demonstrates a sophisticated parameter management approach that separates weights and biases for different optimization strategies:

```python
def get_params(self, weight_decay=0.0):
    weights, biases = [], []
    for name, param in self.named_parameters():
        if 'bias' in name:
            biases += [param]
        else:
            weights += [param]
    return [{'params': weights, 'weight_decay': weight_decay},
            {'params': biases, 'weight_decay': 0.0}]
```

**Sources:** [clearvoice/clearvoice/models/frcrn_se/frcrn.py:265-288]()

This pattern allows for differential regularization strategies where bias parameters are excluded from L2 regularization, which is a common practice in deep learning optimization.

The model architectures in ClearerVoice-Studio follow consistent design patterns that enable modular development, unified inference, and flexible configuration management across diverse speech processing tasks.

---

