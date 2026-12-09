<!-- source: DeepWiki mcp.deepwiki.com · repo Plachtaa/seed-vc · page 7 Technical Reference · fetched 2026-12-09 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/audio.py](modules/audio.py)
- [modules/campplus/DTDNN.py](modules/campplus/DTDNN.py)
- [modules/campplus/layers.py](modules/campplus/layers.py)
- [modules/diffusion_transformer.py](modules/diffusion_transformer.py)
- [modules/flow_matching.py](modules/flow_matching.py)
- [modules/length_regulator.py](modules/length_regulator.py)
- [modules/rmvpe.py](modules/rmvpe.py)

</details>



This page provides detailed technical information about the core components and architecture of the Seed-VC voice conversion system. It serves as a reference for developers who want to understand the implementation details, API interfaces, and internal workings of the system. For user guides on how to use the system, see [Voice Conversion Usage](#4).

## Core System Architecture

The Seed-VC system consists of several interconnected components that work together to perform voice conversion. The diagram below shows the key code modules and their relationships:

```mermaid
graph TD
    subgraph "Feature Extraction"
        RMVPE["RMVPE
        F0 Extraction"]
        CAMPPlus["CAMPPlus
        Style Extraction"]
    end
    
    subgraph "Core Models"
        DiT["DiT
        Diffusion Transformer"]
        CFM["CFM
        Conditional Flow Matching"]
        LengthRegulator["InterpolateRegulator
        Content/Length Adaptation"]
    end
    
    subgraph "Audio Processing"
        MelSpectrogram["MelSpectrogram
        Conversion"]
        AudioUtils["Audio Utilities
        Load/Normalize/Compress"]
    end
    
    RMVPE --> DiT
    RMVPE --> CFM
    CAMPPlus --> DiT
    CAMPPlus --> CFM
    LengthRegulator --> DiT
    LengthRegulator --> CFM
    MelSpectrogram --> RMVPE
    AudioUtils --> MelSpectrogram
```

Sources: [modules/diffusion_transformer.py](), [modules/flow_matching.py](), [modules/rmvpe.py](), [modules/length_regulator.py](), [modules/campplus/DTDNN.py](), [modules/audio.py]()

## Model Architectures

### Diffusion Transformer (DiT)

The Diffusion Transformer (DiT) is a core architecture used in the V1 model of Seed-VC. It implements a transformer-based diffusion model for voice conversion.

```mermaid
classDiagram
    class DiT {
        +in_channels
        +out_channels
        +transformer: Transformer
        +t_embedder: TimestepEmbedder
        +style_in: Linear
        +x_embedder: Linear
        +content_type: str
        +cond_embedder: Embedding
        +cond_projection: Linear
        +forward(x, prompt_x, x_lens, t, style, cond, mask_content)
    }
    
    class Transformer {
        +layers: ModuleList
        +norm: AdaptiveLayerNorm
        +freqs_cis: Tensor
        +causal_mask: Tensor
        +setup_caches(max_batch_size, max_seq_length)
        +forward(x, c, input_pos, mask, context)
    }
    
    class TransformerBlock {
        +attention: Attention
        +feed_forward: FeedForward
        +attention_norm: AdaptiveLayerNorm
        +ffn_norm: AdaptiveLayerNorm
        +forward(x, c, input_pos, freqs_cis, mask)
    }
    
    class Attention {
        +wqkv: Linear
        +wo: Linear
        +n_head: int
        +head_dim: int
        +forward(x, freqs_cis, mask, input_pos)
    }
    
    class FeedForward {
        +w1: Linear
        +w3: Linear
        +w2: Linear
        +forward(x)
    }
    
    class TimestepEmbedder {
        +mlp: Sequential
        +forward(t)
    }
    
    class StyleEmbedder {
        +embedding_table: Embedding
        +style_in: Linear
        +forward(labels, train)
    }
    
    DiT *-- Transformer
    DiT *-- TimestepEmbedder
    DiT *-- StyleEmbedder
    Transformer *-- TransformerBlock
    TransformerBlock *-- Attention
    TransformerBlock *-- FeedForward
```

Sources: [modules/diffusion_transformer.py:407-537]()

#### Key Components

1. **Transformer Architecture**: The DiT model is built around a transformer architecture with self-attention mechanisms, modified to work with diffusion models.

2. **Conditioning Mechanisms**:
   - **Time Conditioning**: The model uses a `TimestepEmbedder` to encode timesteps as embeddings
   - **Style Conditioning**: Style information from the CAMPPlus model is integrated into the model
   - **Content Conditioning**: The model can be conditioned on either discrete or continuous content representations

3. **Processing Pipeline**:
   ```
   Input → Content/Style/Time Embeddings → Transformer → Final Layer → Output
   ```

4. **Attention Mechanism**: Uses a specialized attention module that applies rotary positional embeddings (RoPE) to queries and keys for improved position awareness.

5. **AdaptiveLayerNorm**: Custom layer normalization that allows for conditioning through shift and scale parameters.

Sources: [modules/diffusion_transformer.py:30-48](), [modules/diffusion_transformer.py:194-260]()

### Conditional Flow Matching (CFM)

Conditional Flow Matching (CFM) is used in the V2 model of Seed-VC, implementing a flow-based approach to voice conversion.

```mermaid
classDiagram
    class BASECFM {
        +sigma_min: float
        +in_channels: int
        +criterion: Loss
        +zero_prompt_speech_token: bool
        +inference(mu, x_lens, prompt, style, f0, n_timesteps, temperature)
        +solve_euler(x, x_lens, prompt, mu, style, f0, t_span)
        +forward(x1, x_lens, prompt_lens, mu, style)
    }
    
    class CFM {
        +estimator: DiT
        +__init__(args)
    }
    
    BASECFM <|-- CFM
    CFM *-- DiT
```

Sources: [modules/flow_matching.py:11-156](), [modules/flow_matching.py:159-167]()

#### Inference Process

The CFM model uses an Euler solver to generate outputs through the following process:

1. **Initialization**: Start with Gaussian noise and optional reference prompt
2. **ODE Solving**: Apply the Euler method to solve the differential equation
   ```python
   # Simplified from solve_euler method
   for step in range(1, len(t_span)):
       dt = t_span[step] - t_span[step - 1]
       dphi_dt = estimator(x, prompt_x, x_lens, t, style, mu)
       x = x + dt * dphi_dt
       t = t + dt
   ```
3. **Classifier-Free Guidance**: Optionally apply guidance during generation for better control

Sources: [modules/flow_matching.py:30-112]()

## Feature Extraction Components

### RMVPE (Robust Mel-spectrum Vocal Pitch Estimator)

RMVPE is an advanced F0 (fundamental frequency) extraction model that is more robust than traditional methods like CREPE or JDC.

```mermaid
classDiagram
    class RMVPE {
        +mel_extractor: MelSpectrogram
        +model: E2E
        +cents_mapping: array
        +infer_from_audio(audio, thred)
        +infer_from_audio_batch(audio, thred)
        +mel2hidden(mel)
        +decode(hidden, thred)
        +to_local_average_cents(salience, thred)
    }
    
    class E2E {
        +unet: DeepUnet
        +cnn: Conv2d
        +fc: Sequential
        +forward(mel)
    }
    
    class DeepUnet {
        +encoder: Encoder
        +intermediate: Intermediate
        +decoder: Decoder
        +forward(x)
    }
    
    class MelSpectrogram {
        +mel_basis
        +hann_window
        +forward(audio, keyshift, speed, center)
    }
    
    RMVPE *-- MelSpectrogram
    RMVPE *-- E2E
    E2E *-- DeepUnet
```

Sources: [modules/rmvpe.py:483-637](), [modules/rmvpe.py:330-400]()

#### RMVPE Processing Pipeline

1. **Mel Spectrogram Extraction**: Audio is converted to mel spectrograms
2. **Feature Extraction**: A UNet-based architecture extracts features from the mel spectrogram
3. **F0 Prediction**: The model outputs pitch predictions in cents
4. **Conversion to Hz**: Cents are converted to Hz for use in the voice conversion models

Sources: [modules/rmvpe.py:551-580]()

### CAMPPlus Style Encoder

CAMPPlus is a speaker verification model that has been repurposed to extract style embeddings for voice conversion.

```mermaid
classDiagram
    class CAMPPlus {
        +head: FCM
        +xvector: Sequential
        +stats: StatsPool
        +dense: DenseLayer
        +forward(x, x_lens)
    }
    
    class FCM {
        +conv1: Conv2d
        +bn1: BatchNorm2d
        +layer1
        +layer2
        +conv2: Conv2d
        +bn2: BatchNorm2d
        +forward(x)
    }
    
    class CAMDenseTDNNBlock {
        +forward(x)
    }
    
    class StatsPool {
        +forward(x, x_lens)
    }
    
    class DenseLayer {
        +linear: Conv1d
        +nonlinear
        +forward(x)
    }
    
    CAMPPlus *-- FCM
    CAMPPlus *-- StatsPool
    CAMPPlus *-- DenseLayer
    CAMPPlus o-- CAMDenseTDNNBlock
```

Sources: [modules/campplus/DTDNN.py:50-138](), [modules/campplus/layers.py:166-194]()

#### Key CAMPPlus Components

1. **Feature Extraction**: The FCM (Front-end Convolutional Module) extracts frame-level features from the input spectrogram
2. **TDNN Blocks**: Time-Delay Neural Network blocks capture temporal information
3. **CAM Layers**: Context-Aware Module layers provide attentional weighting of features
4. **Statistics Pooling**: Converts frame-level features to utterance-level by computing mean and standard deviation
5. **Dense Layer**: Projects pooled features to the final embedding dimension

Sources: [modules/campplus/DTDNN.py:13-49](), [modules/campplus/layers.py:84-124]()

## Data Processing Components

### InterpolateRegulator (Length Regulation)

The `InterpolateRegulator` handles the adjustment of sequence lengths and content encoding to synchronize inputs of different temporal dimensions.

```mermaid
classDiagram
    class InterpolateRegulator {
        +sampling_ratios: Tuple
        +interpolate: bool
        +model: Sequential
        +embedding: Embedding
        +is_discrete: bool
        +content_in_proj: Linear
        +f0_embedding: Embedding
        +f0_condition: bool
        +forward(x, ylens, n_quantizers, f0)
    }
```

Sources: [modules/length_regulator.py:28-141]()

#### Key Functionalities

1. **Length Adjustment**: Resamples sequences to match target lengths using interpolation
2. **Discrete/Continuous Handling**: Supports both discrete tokens and continuous representations
3. **F0 Conditioning**: Optionally incorporates F0 information into the content representation
4. **Vector Quantization**: Can apply VQ to continuous representations for improved modeling

Sources: [modules/length_regulator.py:118-140]()

### Audio Processing

The audio processing modules handle conversion between waveforms and spectral representations.

```mermaid
classDiagram
    class MelSpectrogram {
        +n_fft: int
        +hop_length: int
        +win_length: int
        +sampling_rate: int
        +n_mel_channels: int
        +mel_basis: dict
        +hann_window: dict
        +forward(audio, keyshift, speed, center)
    }
```

Sources: [modules/audio.py:406-482](), [modules/rmvpe.py:406-482]()

#### Key Audio Processing Functions

| Function | Purpose |
|----------|---------|
| `mel_spectrogram()` | Converts audio waveforms to mel spectrograms |
| `dynamic_range_compression()` | Applies logarithmic compression to spectrograms |
| `dynamic_range_decompression()` | Reverses compression for audio synthesis |
| `spectral_normalize_torch()` | Normalizes spectrogram magnitudes |
| `load_wav()` | Loads audio files into numpy arrays |

Sources: [modules/audio.py:10-82]()

## Integration and Data Flow

The following diagram illustrates how data flows through the Seed-VC system during inference:

```mermaid
flowchart TD
    subgraph "Input"
        source["Source Audio"]
        reference["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        mel1["mel_spectrogram()"]
        mel2["mel_spectrogram()"]
        
        source --> mel1
        reference --> mel2
        
        mel1 --> rmvpe["RMVPE.infer_from_audio()"]
        mel2 --> rmvpe2["RMVPE.infer_from_audio()"]
        mel2 --> camp["CAMPPlus.forward()"]
        
        rmvpe --> f0["F0 Feature"]
        rmvpe2 --> ref_f0["Reference F0"]
        camp --> style["Style Embedding"]
    end
    
    subgraph "Content Encoding"
        mel1 --> content["Content Encoder"]
        content --> reg["InterpolateRegulator.forward()"]
        f0 --> reg
    end
    
    subgraph "Voice Conversion"
        reg --> model_input["Model Input"]
        style --> model_input
        ref_f0 --> model_input
        
        model_input --> dit_or_cfm["DiT/CFM Model"]
        dit_or_cfm --> converted["Converted Representation"]
    end
    
    converted --> output["Output Audio"]
```

Sources: [modules/flow_matching.py:30-54](), [modules/diffusion_transformer.py:486-536]()

## Key API Reference

### Diffusion Transformer

```python
# DiT model forward method
def forward(self, x, prompt_x, x_lens, t, style, cond, mask_content=False):
    # x: Input mel spectrogram
    # prompt_x: Optional prompt for guiding generation
    # x_lens: Lengths of each sequence in the batch
    # t: Diffusion timestep
    # style: Style embeddings from CAMPPlus
    # cond: Content conditioning
    # mask_content: Whether to mask content for classifier-free guidance
    # Returns: Predicted noise or signal
```

Sources: [modules/diffusion_transformer.py:486-536]()

### Conditional Flow Matching

```python
# CFM inference method
@torch.inference_mode()
def inference(self, mu, x_lens, prompt, style, f0, n_timesteps, temperature=1.0, inference_cfg_rate=0.5):
    # mu: Content embeddings
    # x_lens: Lengths of each sequence
    # prompt: Optional reference prompt
    # style: Style embeddings
    # f0: Fundamental frequency features
    # n_timesteps: Number of diffusion steps
    # temperature: Temperature for noise scaling
    # inference_cfg_rate: Classifier-free guidance rate
    # Returns: Generated mel spectrogram
```

Sources: [modules/flow_matching.py:30-54]()

### RMVPE

```python
# RMVPE inference method
def infer_from_audio(self, audio, thred=0.03):
    # audio: Input audio waveform
    # thred: Confidence threshold for F0 detection
    # Returns: F0 contour in Hz
```

Sources: [modules/rmvpe.py:554-580]()

---

