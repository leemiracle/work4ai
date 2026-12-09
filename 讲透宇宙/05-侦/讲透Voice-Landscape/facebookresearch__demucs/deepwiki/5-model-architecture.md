<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 5 Model Architecture · fetched 2026-12-09 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demucs/augment.py](demucs/augment.py)
- [demucs/demucs.py](demucs/demucs.py)
- [demucs/distrib.py](demucs/distrib.py)
- [demucs/ema.py](demucs/ema.py)
- [demucs/evaluate.py](demucs/evaluate.py)
- [demucs/hdemucs.py](demucs/hdemucs.py)
- [demucs/htdemucs.py](demucs/htdemucs.py)
- [demucs/spec.py](demucs/spec.py)

</details>



This document explains the model architecture of Demucs, a state-of-the-art music source separation system. It covers the various model architectures implemented in the codebase, including the original Demucs, Hybrid Demucs, and Hybrid Transformer Demucs, with a focus on design principles and implementation details. For information about specific pre-trained models and their performance characteristics, see [Models and Variants](#5.1). For details on how models are loaded and managed, see [Model Loading System](#5.2).

## Evolution of Demucs Architecture

Demucs has evolved through several major architectural iterations, each improving separation quality:

```mermaid
graph TD
    A["Demucs v1/v2 (Original)"] --> B["Demucs v3 (Hybrid)"]
    B --> C["Demucs v4 (Hybrid Transformer)"]
    
    A --> |"Waveform domain only"| A1["U-Net with convolutions"]
    B --> |"Dual-domain processing"| B1["Frequency + Time branches"]
    C --> |"Cross-domain attention"| C1["Transformer between domains"]
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
```

Sources: [README.md:12-26](), [demucs/demucs.py:219-448](), [demucs/hdemucs.py:338-794](), [demucs/htdemucs.py:27-660]()

## Architectural Foundations

All Demucs models share a common architectural foundation: they are based on a U-Net structure with an encoder-decoder design. The encoder progressively reduces the temporal resolution while increasing the channel dimension, and the decoder does the opposite to reconstruct the separated sources.

### Original Demucs

The original Demucs model operates entirely in the waveform (time) domain:

```mermaid
graph TD
    subgraph "Demucs Architecture"
        Input["Audio Input"] --> Encoder
        
        subgraph "Encoder"
            Conv1["Conv1d Layers"]
            Skip1["Skip Connections"]
        end
        
        subgraph "Decoder"
            DeConv["ConvTranspose1d Layers"]
            Skip2["Skip Connections"]
        end
        
        subgraph "Processing Features"
            DConv["DConv Residual Branches"]
            LSTM["Optional LSTM"]
            ReLU["Activation Functions"]
        end
        
        Encoder --> LSTM
        LSTM --> Decoder
        
        Encoder -.->|"Skip connections"| Decoder
        
        Decoder --> Sources["Separated Sources"]
    end
```

Sources: [demucs/demucs.py:219-448]()

Key components of the original Demucs:

1. **Encoder Layers**: Series of 1D convolutions with stride to downsample the audio
2. **LSTM**: Optional bidirectional LSTM at the bottleneck
3. **Decoder Layers**: Series of transposed convolutions to upsample back to the original resolution
4. **Skip Connections**: Direct connections from encoder to decoder at matching resolution levels
5. **DConv**: Dilated convolution residual branches for increasing receptive field

## Hybrid Demucs Architecture

Hybrid Demucs (v3) introduces dual-domain processing:

```mermaid
flowchart TD
    subgraph "Hybrid Demucs"
        Input["Audio Input"] --> Split["Split Processing"]
        Split --> TimeBranch["Time Domain Branch"]
        Split --> FreqBranch["Frequency Domain Branch"]
        
        TimeBranch --> |"Encoder Layers"| TimeFeatures["Time Features"]
        FreqBranch --> |"Encoder Layers"| FreqFeatures["Frequency Features"]
        
        TimeFeatures --> |"information exchange"| FreqFeatures
        
        FreqFeatures --> |"Decoder Layers"| FreqOutput["Freq Reconstruction"]
        TimeFeatures --> |"Decoder Layers"| TimeOutput["Time Reconstruction"]
        
        FreqOutput --> Combine["Combine Outputs"]
        TimeOutput --> Combine
        
        Combine --> Output["Separated Sources"]
    end
```

Sources: [demucs/hdemucs.py:338-794]()

The Hybrid Demucs architecture combines the benefits of both time and frequency domain processing:

1. **Frequency Branch**: 
   - Processes the STFT of the input audio
   - Uses 2D convolutions to operate on both time and frequency dimensions
   - Better at handling harmonic content

2. **Time Branch**:
   - Processes the raw waveform directly
   - Uses 1D convolutions along the time axis
   - Better at handling transients and temporal information

3. **Domain Interaction**:
   - Information is exchanged between time and frequency branches
   - The branches are merged at specific layers and then split again

Key implementation details:
- The `HEncLayer` and `HDecLayer` classes handle encoding and decoding in both domains
- Domain-specific processing is controlled by the `freq` parameter
- `DConv` adds dilated convolution residual branches to increase the receptive field

## Hybrid Transformer Demucs Architecture

The Hybrid Transformer Demucs (v4) extends the hybrid architecture with a cross-domain Transformer:

```mermaid
flowchart TD
    subgraph "Hybrid Transformer Demucs"
        Input["Audio Input"] --> Split["Split Processing"]
        Split --> STFTBlock["STFT"]
        Split --> WaveBlock["Waveform"]
        
        STFTBlock --> FreqEnc["Frequency Encoder"]
        WaveBlock --> TimeEnc["Time Encoder"]
        
        FreqEnc --> FreqEmbed["Frequency Features"]
        TimeEnc --> TimeEmbed["Time Features"]
        
        FreqEmbed --> CrossTransformer["Cross-Domain Transformer"]
        TimeEmbed --> CrossTransformer
        
        CrossTransformer --> FreqDecInput["Processed Freq Features"]
        CrossTransformer --> TimeDecInput["Processed Time Features"]
        
        FreqDecInput --> FreqDec["Frequency Decoder"]
        TimeDecInput --> TimeDec["Time Decoder"]
        
        FreqDec --> ISTFTBlock["ISTFT"]
        TimeDec --> WaveOut["Waveform Output"]
        
        ISTFTBlock --> Combine["Combine Outputs"]
        WaveOut --> Combine
        
        Combine --> Output["Separated Sources"]
    end
```

Sources: [demucs/htdemucs.py:27-660](), [demucs/hdemucs.py:338-794]()

The key enhancement in HTDemucs is the cross-domain Transformer, which enables more effective information sharing between time and frequency domains:

1. **Cross-Domain Transformer**:
   - Replaces the simple information exchange in Hybrid Demucs
   - Uses self-attention within each domain
   - Uses cross-attention across domains
   - Enhances the model's ability to correlate time and frequency features

2. **Transformer Implementation**:
   - Position embeddings to provide temporal context
   - Multi-head attention for each domain
   - Layer normalization and residual connections
   - Optional sparse attention mechanisms for efficiency

## Detailed Model Components

Let's examine the key building blocks used across all Demucs models:

### Encoder and Decoder Layers

```mermaid
classDiagram
    class HEncLayer {
        +chin: int
        +chout: int
        +stride: int
        +kernel_size: int
        +freq: bool
        +conv: Conv1d/Conv2d
        +norm1: GroupNorm
        +rewrite: Conv1d/Conv2d
        +norm2: GroupNorm
        +dconv: DConv
        +forward(x, inject)
    }
    
    class HDecLayer {
        +chin: int
        +chout: int
        +stride: int
        +kernel_size: int
        +freq: bool
        +last: bool
        +conv_tr: ConvTranspose1d/ConvTranspose2d
        +norm2: GroupNorm
        +rewrite: Conv1d/Conv2d
        +norm1: GroupNorm
        +dconv: DConv
        +forward(x, skip, length)
    }
    
    class DConv {
        +channels: int
        +compress: float
        +depth: int
        +layers: ModuleList
        +forward(x)
    }
    
    HEncLayer --> DConv
    HDecLayer --> DConv
```

Sources: [demucs/hdemucs.py:69-158](), [demucs/hdemucs.py:256-335](), [demucs/demucs.py:86-154]()

Key characteristics:

1. **HEncLayer**:
   - Handles both time (1D) and frequency (2D) domain encoding
   - Optional dilated convolution residual branch (DConv)
   - Supports injection of features from the other domain
   - GroupNorm for normalization (after certain layers)

2. **HDecLayer**:
   - Mirrors the encoder with transposed convolutions
   - Handles skip connections from the encoder
   - Supports both time and frequency domains
   - Final layer applies no activation function

3. **DConv**:
   - Provides a residual branch with dilated convolutions
   - Increases receptive field without increasing parameter count
   - Optional LSTM and attention mechanisms
   - Compression to reduce computational cost

### STFT and Signal Processing

The frequency domain branch operates on the spectrogram obtained through Short-Time Fourier Transform (STFT):

```mermaid
flowchart LR
    subgraph "STFT Processing"
        Input["Audio Waveform"] --> Padding["Padding"]
        Padding --> STFT["STFT Operation"]
        STFT --> Magnitude["Magnitude/CAC"]
        
        Magnitude --> Processing["Model Processing"]
        
        Processing --> Mask["Apply Mask/CAC"]
        Mask --> ISTFT["ISTFT Operation"]
        ISTFT --> Output["Reconstructed Waveform"]
    end
```

Sources: [demucs/hdemucs.py:587-631](), [demucs/spec.py:11-47]()

Key operations:

1. **STFT** (implemented in `_spec` method):
   - Converts waveform to complex spectrogram
   - Uses padding to ensure proper alignment with the time branch
   - Parameters: nfft=4096, hop_length=nfft//4 (75% overlap)

2. **Magnitude Extraction** (in `_magnitude` method):
   - Either extracts magnitude or uses complex-as-channels (CAC) approach
   - CAC treats real and imaginary parts as separate channels

3. **Mask Application** (in `_mask` method):
   - Applies the model's output as a mask to the input spectrogram
   - Supports complex-as-channels or Wiener filtering

4. **ISTFT** (implemented in `_ispec` method):
   - Converts processed spectrogram back to waveform
   - Removes padding to ensure proper output length

### Cross-Domain Transformer

The Hybrid Transformer Demucs model incorporates a Transformer to enhance information exchange between domains:

```mermaid
flowchart TD
    subgraph "Cross-Domain Transformer"
        TimeFeatures["Time Features"] --> TimeEmbed["Time Position Embedding"]
        FreqFeatures["Frequency Features"] --> FreqEmbed["Frequency Position Embedding"]
        
        TimeEmbed --> SelfAttnTime["Self-Attention (Time)"]
        FreqEmbed --> SelfAttnFreq["Self-Attention (Frequency)"]
        
        SelfAttnTime --> CrossAttnTime["Cross-Attention (Time→Freq)"]
        SelfAttnFreq --> CrossAttnFreq["Cross-Attention (Freq→Time)"]
        
        CrossAttnTime --> FFNTime["Feed-Forward Network"]
        CrossAttnFreq --> FFNFreq["Feed-Forward Network"]
        
        FFNTime --> OutputTime["Processed Time Features"]
        FFNFreq --> OutputFreq["Processed Frequency Features"]
    end
```

Sources: [demucs/htdemucs.py:384-418]()

The cross-domain Transformer implementation:

1. **Positional Embeddings**:
   - Provides temporal context to the otherwise permutation-invariant attention
   - Supports sinusoidal, learned, or Continuous Audio Position Encoding (CAPE)

2. **Self-Attention**:
   - Allows each element within a domain to attend to all other elements
   - Multi-head attention for learning different relationship patterns

3. **Cross-Attention**:
   - Enables information exchange between time and frequency domains
   - Helps correlate time and frequency features for better separation

4. **Feed-Forward Networks**:
   - Processes the attention outputs
   - Includes normalization and residual connections

## Forward Pass Flow

The following diagram illustrates the data flow during a forward pass through the Hybrid Transformer Demucs model:

```mermaid
sequenceDiagram
    participant Input as Audio Input
    participant TimeBranch as Time Branch
    participant FreqBranch as Frequency Branch
    participant Transformer as Cross Transformer
    participant Output as Separated Sources
    
    Input->>FreqBranch: STFT & Normalize
    Input->>TimeBranch: Normalize
    
    loop For each encoder layer
        FreqBranch->>FreqBranch: HEncLayer
        TimeBranch->>TimeBranch: HEncLayer
        Note over FreqBranch,TimeBranch: Save skip connections
        
        alt Last encoder layer
            TimeBranch-->>FreqBranch: Inject time features
        end
    end
    
    FreqBranch->>Transformer: Frequency features
    TimeBranch->>Transformer: Time features
    
    Transformer->>FreqBranch: Enhanced frequency features
    Transformer->>TimeBranch: Enhanced time features
    
    loop For each decoder layer
        FreqBranch->>FreqBranch: HDecLayer with skip connection
        TimeBranch->>TimeBranch: HDecLayer with skip connection
    end
    
    FreqBranch->>Output: ISTFT & unnormalize
    TimeBranch->>Output: Unnormalize
    
    Output->>Output: Combine outputs
```

Sources: [demucs/htdemucs.py:527-660](), [demucs/hdemucs.py:690-794]()

Key steps in the forward pass:

1. **Input Processing**:
   - Time branch: Normalize waveform
   - Frequency branch: STFT, extract magnitude/CAC, normalize

2. **Encoder Path**:
   - Process through encoder layers in both branches
   - Save skip connections for the decoder
   - Exchange information between branches at certain layers

3. **Transformer Processing**:
   - Apply cross-domain Transformer to the bottleneck features
   - Share information between time and frequency domains

4. **Decoder Path**:
   - Process through decoder layers using skip connections
   - Separate reconstruction in both domains

5. **Output Processing**:
   - Frequency branch: Apply mask, perform ISTFT
   - Time branch: Direct waveform output
   - Combine outputs from both branches
   - Unnormalize to original scale

## Model Configuration and Parameters

The model architecture supports extensive configuration options to control various aspects:

| Component | Parameters | Description |
|-----------|------------|-------------|
| **General** | `sources`, `audio_channels`, `channels` | Output sources, input/output channels, initial hidden channels |
| **STFT** | `nfft`, `hop_length` | FFT size and hop length for spectrogram |
| **Network** | `depth`, `growth` | Encoder/decoder depth, channel growth factor |
| **Convolution** | `kernel_size`, `stride` | Kernel size and stride for convolutions |
| **Frequency** | `freq_emb`, `multi_freqs` | Frequency embedding, multi-band processing |
| **Residual** | `dconv_mode`, `dconv_depth` | Dilated convolution configuration |
| **Transformer** | `t_layers`, `t_heads` | Number of transformer layers and attention heads |
| **Attention** | `t_sparse_self_attn`, `t_sparse_cross_attn` | Sparse attention options |
| **Output** | `cac`, `wiener_iters` | Complex-as-channels, Wiener filtering iterations |

Sources: [demucs/htdemucs.py:55-222](), [demucs/hdemucs.py:365-410](), [demucs/demucs.py:220-255]()

## Model Implementation Details

### HDemucs Class

The `HDemucs` class implements the Hybrid Demucs architecture with the following structure:

```python
class HDemucs(nn.Module):
    def __init__(self, sources, audio_channels=2, channels=48, ...):
        # Initialize model components
        self.encoder = nn.ModuleList()  # Frequency branch encoders
        self.decoder = nn.ModuleList()  # Frequency branch decoders
        self.tencoder = nn.ModuleList()  # Time branch encoders
        self.tdecoder = nn.ModuleList()  # Time branch decoders
        
        # Build encoder/decoder layers
        for index in range(depth):
            # Create and add encoder layers for both branches
            # Create and add decoder layers for both branches
            
    def forward(self, mix):
        # Process input through both branches
        # Combine outputs
```

Sources: [demucs/hdemucs.py:338-794]()

### HTDemucs Class

The `HTDemucs` class extends `HDemucs` with a cross-domain Transformer:

```python
class HTDemucs(nn.Module):
    def __init__(self, sources, audio_channels=2, channels=48, ...):
        # Similar initialization to HDemucs
        # Additional Transformer components
        self.crosstransformer = CrossTransformerEncoder(
            dim=transformer_channels,
            # Transformer configuration parameters
        )
        
    def forward(self, mix):
        # Similar processing to HDemucs
        # Additional Transformer processing
        if self.crosstransformer:
            x, xt = self.crosstransformer(x, xt)
```

Sources: [demucs/htdemucs.py:27-660]()

## Performance Considerations

The model architecture has several performance optimizations:

1. **Chunked Processing**:
   - Audio is processed in chunks to reduce memory requirements
   - Overlap-add technique for smooth reconstruction

2. **Multi-band Processing**:
   - Optional multi-frequency band processing through the `MultiWrap` class
   - Different processing for different frequency ranges

3. **Sparse Attention**:
   - Optional sparse attention mechanisms in the Transformer
   - Reduces computational complexity for long sequences

4. **Complex-as-Channels**:
   - Efficient handling of complex spectrograms
   - Avoids explicit phase reconstruction

Sources: [demucs/hdemucs.py:160-254](), [demucs/htdemucs.py:203-224]()

## Summary

The Demucs model architecture has evolved from a simple U-Net in the time domain to a sophisticated hybrid model with cross-domain Transformer components. The key advantages of the latest architecture include:

1. **Dual-domain processing** leveraging the strengths of both time and frequency domains
2. **Cross-domain information exchange** through transformer attention mechanisms
3. **Flexible configuration** through extensive parameterization
4. **Efficient implementation** with various performance optimizations

This architecture has enabled state-of-the-art performance in music source separation tasks, achieving SDR scores above 9.0 dB on standard benchmarks.

---

