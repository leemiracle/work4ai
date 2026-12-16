<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/liquid-audio · page 3 Conformer Audio Processing Pipeline · fetched 2026-11-26 -->

# Conformer Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/conformer/__init__.py](src/liquid_audio/model/conformer/__init__.py)
- [src/liquid_audio/model/conformer/encoder.py](src/liquid_audio/model/conformer/encoder.py)
- [src/liquid_audio/model/conformer/processor.py](src/liquid_audio/model/conformer/processor.py)

</details>



## Purpose and Scope

The Conformer Audio Processing Pipeline implements the core audio feature extraction system for the LFM2-Audio model. This pipeline transforms raw audio spectrograms into encoded representations suitable for downstream speech processing tasks. The implementation is based on the Conformer architecture from "Conformer: Convolution-augmented Transformer for Speech Recognition" and is adapted from NVIDIA NeMo.

For information about the broader LFM2 model architecture that uses these audio features, see [Core LFM2 Audio Architecture](#2).

Detailed technical specifications are covered in the following child pages:
- [Conformer Encoder Architecture](#3.1) — Detailed explanation of the `ConformerEncoder` class, its layers, attention mechanisms, and streaming capabilities.
- [Audio Preprocessing](#3.2) — Documentation of the audio preprocessing pipeline including `AudioToMelSpectrogramPreprocessor` and feature extraction.
- [Attention Mechanisms](#3.3) — Explanation of multi-head attention implementations including relative positional encoding and local attention.
- [Subsampling and Core Modules](#3.4) — Documentation of the subsampling strategies (e.g., `ConvSubsampling`) and core `ConformerLayer` components.

## System Architecture Overview

The Conformer pipeline processes audio through multiple stages, from raw spectrograms to encoded representations. The `ConformerEncoder` acts as the primary orchestrator for these stages.

### Audio Pipeline Flow

```mermaid
graph TB
    subgraph "Input Processing"
        RAW["Raw Audio Spectrograms<br/>(B, feat_in, T)"]
        CONFIG["ConformerEncoderConfig"]
    end
    
    subgraph "ConformerEncoder Pipeline"
        SUBSAMPLE["ConvSubsampling<br/>pre_encode"]
        POSENC["RelPositionalEncoding<br/>pos_enc"]
        LAYERS["ConformerLayer Stack<br/>layers[0..n_layers-1]"]
        PROJ["Output Projection<br/>out_proj"]
    end
    
    subgraph "Output"
        ENCODED["Encoded Audio<br/>(B, feat_out, T')"]
        LENGTHS["Sequence Lengths"]
    end
    
    subgraph "Streaming Support"
        CACHE_CH["cache_last_channel"]
        CACHE_TIME["cache_last_time"] 
        STREAM_CFG["CacheAwareStreamingConfig<br/>streaming_cfg"]
    end
    
    RAW --> SUBSAMPLE
    CONFIG --> SUBSAMPLE
    CONFIG --> POSENC
    CONFIG --> LAYERS
    
    SUBSAMPLE --> POSENC
    POSENC --> LAYERS
    LAYERS --> PROJ
    PROJ --> ENCODED
    LAYERS --> LENGTHS
    
    STREAM_CFG --> CACHE_CH
    STREAM_CFG --> CACHE_TIME
    CACHE_CH --> LAYERS
    CACHE_TIME --> LAYERS
```

Sources: [src/liquid_audio/model/conformer/encoder.py:59-150](), [src/liquid_audio/model/conformer/encoder.py:365-488]()

## ConformerEncoder Configuration and Core Class

The `ConformerEncoderConfig` dataclass defines all configuration parameters for the encoder, while the `ConformerEncoder` class implements the complete audio processing pipeline.

### ConformerEncoder Class Structure

```mermaid
graph TB
    subgraph "ConformerEncoder Class"
        INIT["ConformerEncoder.__init__"]
        FORWARD["ConformerEncoder.forward"]
        FORWARD_INT["ConformerEncoder.forward_internal"]
        STREAM_SETUP["ConformerEncoder.setup_streaming_params"]
        MASK_CREATE["ConformerEncoder._create_masks"]
    end
    
    subgraph "Key Components"
        PRE_ENC["pre_encode: ConvSubsampling"]
        POS_ENC["pos_enc: RelPositionalEncoding"]
        LAYER_LIST["layers: nn.ModuleList[ConformerLayer]"]
        OUT_PROJ["out_proj: nn.Linear"]
    end
    
    subgraph "Configuration"
        CFG["ConformerEncoderConfig"]
        STREAM_CFG["streaming_cfg: CacheAwareStreamingConfig"]
    end
    
    INIT --> PRE_ENC
    INIT --> POS_ENC  
    INIT --> LAYER_LIST
    INIT --> OUT_PROJ
    CFG --> INIT
    
    FORWARD --> FORWARD_INT
    FORWARD_INT --> MASK_CREATE
    STREAM_SETUP --> STREAM_CFG
```

Sources: [src/liquid_audio/model/conformer/encoder.py:31-58](), [src/liquid_audio/model/conformer/encoder.py:59-216]()

## Audio Preprocessing and Subsampling

The preprocessing stage converts input audio spectrograms into suitable representations for the Conformer layers through subsampling and dimensionality transformation. This involves the `AudioPreprocessor` interface and its implementations.

### Preprocessing Pipeline Flow

```mermaid
graph LR
    subgraph "Input Format"
        AUDIO_IN["audio_signal<br/>(B, feat_in, T)"]
        LEN_IN["length: Tensor"]
    end
    
    subgraph "Preprocessing Logic"
        TRANSPOSE["torch.transpose(1, 2)<br/>→ (B, T, feat_in)"]
        SUBSAMPLE_CHECK{"subsampling_factor > 1?"}
        CONV_SUB["ConvSubsampling<br/>or StackingSubsampling"]
        LINEAR_SUB["nn.Linear(feat_in, d_model)"]
    end
    
    subgraph "Output Format"
        AUDIO_OUT["audio_signal<br/>(B, T', d_model)"]
        LEN_OUT["updated lengths"]
    end
    
    AUDIO_IN --> TRANSPOSE
    TRANSPOSE --> SUBSAMPLE_CHECK
    SUBSAMPLE_CHECK -->|Yes| CONV_SUB
    SUBSAMPLE_CHECK -->|No| LINEAR_SUB
    CONV_SUB --> AUDIO_OUT
    LINEAR_SUB --> AUDIO_OUT
    LEN_IN --> LEN_OUT
```

Sources: [src/liquid_audio/model/conformer/processor.py:28-74](), [src/liquid_audio/model/conformer/encoder.py:625-637]()

For details, see [Audio Preprocessing](#3.2) and [Subsampling and Core Modules](#3.4).

## Core Conformer Layer Processing

The heart of the Conformer architecture consists of stacked `ConformerLayer` modules that combine feed-forward networks, multi-head attention, and convolutional modules.

### Layer Processing Flow

Each audio sequence passes through multiple Conformer layers with the following processing pattern:

```mermaid
graph TB
    subgraph "Per-Layer Processing"
        INPUT["Layer Input<br/>audio_signal"]
        FF1["Feed Forward 1"]
        ATTN["Multi-Head Attention<br/>self_attn"]
        CONV["Convolutional Module"]
        FF2["Feed Forward 2"]
        OUTPUT["Layer Output"]
        
        CACHE_IN["cache_last_channel[lth]<br/>cache_last_time[lth]"]
        CACHE_OUT["Updated Caches"]
    end
    
    subgraph "Supporting Components"
        POS_EMB["pos_emb"]
        ATT_MASK["att_mask"]
        PAD_MASK["pad_mask"]
    end
    
    INPUT --> FF1
    FF1 --> ATTN
    ATTN --> CONV
    CONV --> FF2
    FF2 --> OUTPUT
    
    POS_EMB --> ATTN
    ATT_MASK --> ATTN
    PAD_MASK --> ATTN
    CACHE_IN --> ATTN
    ATTN --> CACHE_OUT
```

Sources: [src/liquid_audio/model/conformer/encoder.py:673-706](), [src/liquid_audio/model/conformer/encoder.py:447-469]()

For details, see [Conformer Encoder Architecture](#3.1).

## Streaming and Caching Support

The Conformer encoder provides comprehensive streaming support for real-time audio processing through sophisticated caching mechanisms defined in `CacheAwareStreamingConfig`.

### Cache State Management

```mermaid
graph TB
    subgraph "Cache Inputs"
        CACHE_CH_IN["cache_last_channel<br/>(n_layers, B, cache_size, d_model)"]
        CACHE_TIME_IN["cache_last_time<br/>(n_layers, B, d_model, conv_context)"]
        CACHE_LEN_IN["cache_last_channel_len<br/>(B,)"]
    end
    
    subgraph "Processing"
        LAYER_PROC["Layer Processing<br/>with Cache Updates"]
        CACHE_TRIM["Cache Trimming<br/>streaming_cfg.cache_drop_size"]
    end
    
    subgraph "Cache Outputs"
        CACHE_CH_OUT["cache_last_channel_next"]
        CACHE_TIME_OUT["cache_last_time_next"]
        CACHE_LEN_OUT["cache_last_channel_next_len"]
    end
    
    CACHE_CH_IN --> LAYER_PROC
    CACHE_TIME_IN --> LAYER_PROC
    CACHE_LEN_IN --> LAYER_PROC
    
    LAYER_PROC --> CACHE_TRIM
    CACHE_TRIM --> CACHE_CH_OUT
    CACHE_TRIM --> CACHE_TIME_OUT
    CACHE_TRIM --> CACHE_LEN_OUT
```

Sources: [src/liquid_audio/model/conformer/encoder.py:924-1069](), [src/liquid_audio/model/conformer/utils.py:28-40]()

For details, see [Conformer Encoder Architecture](#3.1).

---

