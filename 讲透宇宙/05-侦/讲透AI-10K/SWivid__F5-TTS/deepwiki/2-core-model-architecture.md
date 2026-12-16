<!-- source: DeepWiki mcp.deepwiki.com · repo SWivid/F5-TTS · page 2 Core Model Architecture · fetched 2026-11-19 -->

# Core Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/model/backbones/dit.py](src/f5_tts/model/backbones/dit.py)
- [src/f5_tts/model/backbones/mmdit.py](src/f5_tts/model/backbones/mmdit.py)
- [src/f5_tts/model/backbones/unett.py](src/f5_tts/model/backbones/unett.py)
- [src/f5_tts/model/cfm.py](src/f5_tts/model/cfm.py)
- [src/f5_tts/model/utils.py](src/f5_tts/model/utils.py)

</details>



This document explains the fundamental architecture of the F5-TTS and E2-TTS models, focusing on the core components, data flow, and key technical features. For details about the Flow Matching approach specifically, see [Flow Matching Approach](#2.1). For vocoder integration, see [Vocoder Integration](#2.2).

## Model Overview

F5-TTS implements a text-to-speech synthesis system using Conditional Flow Matching (CFM) as its core generation technique. The architecture centers around the `CFM` class in [src/f5_tts/model/cfm.py:33-303](), which wraps different transformer backbone architectures to generate mel spectrograms from text input.

Three transformer backbone variants are implemented:

| Backbone | Class | File | Architecture Type |
|----------|-------|------|-------------------|
| **F5-TTS** | `DiT` | `dit.py` | Diffusion Transformer with ConvNeXt V2 blocks |
| **F5-TTS Multi-Modal** | `MMDiT` | `mmdit.py` | Multi-Modal Diffusion Transformer |
| **E2-TTS** | `UNetT` | `unett.py` | Flat-UNet Transformer with skip connections |

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/backbones/dit.py:102-260](), [src/f5_tts/model/backbones/mmdit.py:84-213](), [src/f5_tts/model/backbones/unett.py:106-274]()

## Core Architecture Components

### CFM Model Wrapper and Transformer Backbones

```mermaid
flowchart TB
    subgraph "CFM Model Wrapper"
        CFM["CFM<br>(cfm.py:33-303)"]
        CFMsample["CFM.sample()<br>Inference method"]
        CFMforward["CFM.forward()<br>Training method"]
        MelSpec["MelSpec<br>Audio preprocessing"]
    end
    
    subgraph "Transformer Backbones"
        DiT["DiT<br>(dit.py:102-260)"]
        MMDiT["MMDiT<br>(mmdit.py:84-213)"]
        UNetT["UNetT<br>(unett.py:106-274)"]
    end
    
    subgraph "Embedding Layers"
        DiTTextEmbed["dit.TextEmbedding<br>(dit.py:31-79)"]
        DiTInputEmbed["dit.InputEmbedding<br>(dit.py:84-97)"]
        MMDiTTextEmbed["mmdit.TextEmbedding<br>(mmdit.py:29-61)"]
        MMDiTAudioEmbed["mmdit.AudioEmbedding<br>(mmdit.py:66-79)"]
        UNetTTextEmbed["unett.TextEmbedding<br>(unett.py:35-83)"]
        UNetTInputEmbed["unett.InputEmbedding<br>(unett.py:88-101)"]
    end
    
    CFM --> DiT
    CFM --> MMDiT
    CFM --> UNetT
    CFM --> MelSpec
    
    DiT --> DiTTextEmbed
    DiT --> DiTInputEmbed
    MMDiT --> MMDiTTextEmbed
    MMDiT --> MMDiTAudioEmbed
    UNetT --> UNetTTextEmbed
    UNetT --> UNetTInputEmbed
```

### Transformer Block Components

```mermaid
flowchart TB
    subgraph "DiT Architecture Components"
        DiTBlock["DiTBlock<br>Diffusion transformer block"]
        DiTTime["TimestepEmbedding<br>Time conditioning"]
        DiTRope["RotaryEmbedding<br>Positional encoding"]
        DiTNorm["AdaLayerNorm_Final<br>Adaptive normalization"]
    end
    
    subgraph "MMDiT Architecture Components"
        MMDiTBlock["MMDiTBlock<br>Multi-modal block"]
        MMDiTTime["TimestepEmbedding<br>Time conditioning"]
        MMDiTRope["RotaryEmbedding<br>Positional encoding"]
        MMDiTNorm["AdaLayerNorm_Final<br>Adaptive normalization"]
    end
    
    subgraph "UNetT Architecture Components"
        UNetTAttn["Attention<br>Standard attention"]
        UNetTFF["FeedForward<br>Feed-forward network"]
        UNetTTime["TimestepEmbedding<br>Time conditioning"]
        UNetTRope["RotaryEmbedding<br>Positional encoding"]
        UNetTNorm["RMSNorm<br>Root mean square norm"]
    end
    
    subgraph "Shared Utilities"
        ConvNeXtV2["ConvNeXtV2Block<br>Feature extraction"]
        ConvPosEmbed["ConvPositionEmbedding<br>Convolutional positional encoding"]
    end
    
    DiTBlock --> DiTTime
    DiTBlock --> DiTRope
    DiTBlock --> DiTNorm
    DiTBlock --> ConvNeXtV2
    DiTBlock --> ConvPosEmbed
    
    MMDiTBlock --> MMDiTTime
    MMDiTBlock --> MMDiTRope
    MMDiTBlock --> MMDiTNorm
    
    UNetTAttn --> UNetTTime
    UNetTAttn --> UNetTRope
    UNetTAttn --> UNetTNorm
    UNetTFF --> UNetTNorm
```

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/backbones/dit.py:102-164](), [src/f5_tts/model/backbones/mmdit.py:84-143](), [src/f5_tts/model/backbones/unett.py:106-179]()

### 1. Conditional Flow Matching (CFM)

The `CFM` class in [src/f5_tts/model/cfm.py:33-303]() serves as the main model wrapper, implementing the conditional flow matching algorithm. It manages both training and inference processes through two primary methods:

#### Key Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `CFM.forward()` | Training | Flow matching loss computation, random masking, classifier-free guidance |
| `CFM.sample()` | Inference | ODE sampling, classifier-free guidance, vocoder integration |

#### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `transformer` | `nn.Module` | Required | Backbone transformer (DiT, MMDiT, or UNetT) |
| `sigma` | `float` | `0.0` | Noise level for conditioning |
| `audio_drop_prob` | `float` | `0.3` | Probability of dropping audio conditioning during training |
| `cond_drop_prob` | `float` | `0.2` | Probability of dropping all conditioning during training |
| `frac_lengths_mask` | `tuple` | `(0.7, 1.0)` | Fraction of sequence to mask for training |
| `odeint_kwargs` | `dict` | `{"method": "euler"}` | ODE solver configuration |

#### Training Flow Implementation

The `CFM.forward()` method implements the training process:

1. **Input Processing**: Converts raw audio to mel spectrograms via `self.mel_spec()`
2. **Random Masking**: Generates random span masks using `mask_from_frac_lengths()`
3. **Flow Matching**: Computes interpolated states `φ = (1-t)*x0 + t*x1`
4. **Classifier-Free Guidance**: Randomly drops conditioning based on `audio_drop_prob` and `cond_drop_prob`
5. **Loss Computation**: MSE loss between predicted and true flow vectors

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/cfm.py:230-303]()

### 2. Transformer Backbone Architectures

The model implements three distinct transformer backbone architectures, each with specific design patterns:

#### DiT (Diffusion Transformer)

The `DiT` class in [src/f5_tts/model/backbones/dit.py:102-260]() implements the F5-TTS architecture:

**Key Components:**
- `TextEmbedding`: Processes text input with optional ConvNeXt V2 blocks
- `InputEmbedding`: Combines noised audio, conditioning audio, and text embeddings
- `DiTBlock`: Transformer blocks with adaptive layer normalization
- `RotaryEmbedding`: Rotary positional embeddings for sequence modeling

**Architecture Features:**
- Unified sequence processing (audio + text concatenated)
- Adaptive layer normalization conditioned on timestep
- Optional long skip connections via `long_skip_connection`
- Checkpoint activation support for memory efficiency

#### MMDiT (Multi-Modal Diffusion Transformer)

The `MMDiT` class in [src/f5_tts/model/backbones/mmdit.py:84-213]() implements multi-modal processing:

**Key Components:**
- `TextEmbedding`: Separate text processing with sinusoidal positional embeddings
- `AudioEmbedding`: Audio-specific embedding layer
- `MMDiTBlock`: Multi-modal transformer blocks with joint attention
- Separate rotary embeddings for audio and text sequences

**Architecture Features:**
- Separate processing streams for audio and text
- Cross-modal attention in `MMDiTBlock`
- Context-aware processing with `context_pre_only` for final layer

#### UNetT (UNet Transformer)

The `UNetT` class in [src/f5_tts/model/backbones/unett.py:106-274]() implements E2-TTS architecture:

**Key Components:**
- `TextEmbedding`: Text processing with ConvNeXt V2 blocks
- `InputEmbedding`: Input combination layer
- Standard `Attention` and `FeedForward` layers
- `RMSNorm`: Root mean square normalization

**Architecture Features:**
- U-Net style skip connections between encoder and decoder layers
- Configurable skip connection types: `"add"`, `"concat"`, or `"none"`
- Timestep embedding packed into sequence: `[t, x1, x2, ..., xn]`
- Symmetric encoder-decoder structure

Sources: [src/f5_tts/model/backbones/dit.py:102-164](), [src/f5_tts/model/backbones/mmdit.py:84-143](), [src/f5_tts/model/backbones/unett.py:106-179]()

### 3. Embedding and Processing Components

Each transformer backbone implements specialized embedding layers for input processing:

#### Text Embedding Implementations

All three backbones implement `TextEmbedding` classes with varying capabilities:

| Backbone | Text Embedding Features | Key Methods |
|----------|------------------------|-------------|
| **DiT** | ConvNeXt V2 blocks, sinusoidal positional embeddings | `forward(text, seq_len, drop_text)` |
| **MMDiT** | Sinusoidal positional embeddings, padding mask | `forward(text, drop_text)` |
| **UNetT** | ConvNeXt V2 blocks, sinusoidal positional embeddings | `forward(text, seq_len, drop_text)` |

#### Input Embedding Implementations

**DiT and UNetT InputEmbedding:**
- Combines: noised audio (`x`) + conditioning audio (`cond`) + text embeddings
- Projection: `Linear(mel_dim * 2 + text_dim, out_dim)`
- Adds convolutional positional embeddings

**MMDiT AudioEmbedding:**
- Combines: noised audio (`x`) + conditioning audio (`cond`)
- Projection: `Linear(2 * mel_dim, out_dim)`
- Separate from text processing stream

#### MelSpec Integration

The `MelSpec` component handles audio preprocessing:
- Converts raw audio waveforms to mel spectrograms
- Integrated into `CFM.__init__()` as `self.mel_spec`
- Supports different mel spectrogram backends
- Configurable parameters for mel extraction

Sources: [src/f5_tts/model/backbones/dit.py:31-97](), [src/f5_tts/model/backbones/mmdit.py:29-79](), [src/f5_tts/model/backbones/unett.py:35-101](), [src/f5_tts/model/cfm.py:55-58]()

### 4. Attention Mechanisms

The model implements sophisticated attention mechanisms:

1. **Attention**:
   - Standard multi-head attention
   - Optional rotary positional embeddings
   - QK normalization

2. **AttnProcessor and JointAttnProcessor**:
   - Process attention operations for self-attention and cross-attention
   - Integrate with PyTorch's scaled dot-product attention
   - Support for masking and positional embeddings

Sources: [src/f5_tts/model/modules.py:360-604]()

### 5. Position and Time Encoding

Several position embedding methods are utilized:

1. **SinusPositionEmbedding**:
   - Sine and cosine-based embeddings
   - Similar to those used in Transformer models

2. **ConvPositionEmbedding**:
   - Convolutional-based positional encoding
   - Uses stacked 1D convolutions

3. **TimestepEmbedding**:
   - Encodes diffusion timesteps
   - Transforms sinusoidal embeddings through MLP

Sources: [src/f5_tts/model/modules.py:149-161](), [src/f5_tts/model/modules.py:167-190](), [src/f5_tts/model/modules.py:721-731]()

## Data Flow and Processing

### Training Data Flow

```mermaid
flowchart TD
    subgraph "CFM.forward() Training Process"
        T_inp["inp: float[b n d]<br>Raw audio or mel"]
        T_text["text: int[b nt]<br>Text tokens"]
        T_lens["lens: int[b]<br>Sequence lengths"]
        
        T_inp --> T_melspec["self.mel_spec(inp)<br>Convert to mel if needed"]
        T_melspec --> T_x1["x1: Target mel spectrogram"]
        
        T_x1 --> T_x0["x0: torch.randn_like(x1)<br>Gaussian noise"]
        T_x0 --> T_time["time: torch.rand((batch,))<br>Random timestep"]
        T_time --> T_phi["φ = (1-t)*x0 + t*x1<br>Flow interpolation"]
        
        T_lens --> T_mask["mask_from_frac_lengths()<br>Random span masking"]
        T_mask --> T_cond["cond: torch.where(mask, 0, x1)<br>Masked conditioning"]
        
        T_phi --> T_transformer["self.transformer(x=φ, cond=cond, text=text, time=time)"]
        T_cond --> T_transformer
        T_text --> T_transformer
        T_transformer --> T_pred["pred: Predicted flow"]
        
        T_x1 --> T_flow["flow = x1 - x0<br>True flow"]
        T_x0 --> T_flow
        T_pred --> T_loss["F.mse_loss(pred, flow)<br>Flow matching loss"]
        T_flow --> T_loss
    end
```

### Inference Data Flow

```mermaid
flowchart TD
    subgraph "CFM.sample() Inference Process"
        I_cond["cond: float[b n d]<br>Reference audio"]
        I_text["text: int[b nt]<br>Text tokens"]
        I_duration["duration: int[b]<br>Target duration"]
        
        I_cond --> I_melspec["self.mel_spec(cond)<br>Convert to mel if needed"]
        I_melspec --> I_step_cond["step_cond: Conditioning signal"]
        
        I_duration --> I_y0["y0: torch.randn(dur, num_channels)<br>Initial noise"]
        I_y0 --> I_fn["fn(t, x): ODE function"]
        I_step_cond --> I_fn
        I_text --> I_fn
        
        I_fn --> I_transformer["self.transformer(x=x, cond=step_cond, text=text, time=t)"]
        I_transformer --> I_pred["pred: Flow prediction"]
        
        I_pred --> I_ode["odeint(fn, y0, t, **odeint_kwargs)<br>ODE solver"]
        I_ode --> I_trajectory["trajectory: Sampling trajectory"]
        I_trajectory --> I_sampled["sampled = trajectory[-1]<br>Final sample"]
        
        I_sampled --> I_out["out: torch.where(cond_mask, cond, sampled)<br>Combine with conditioning"]
        I_out --> I_vocoder["vocoder(out)<br>Optional vocoder"]
        I_vocoder --> I_audio["Generated audio"]
    end
```

### Transformer Forward Pass

```mermaid
flowchart TD
    subgraph "Transformer Backbone Processing"
        TF_x["x: Noised audio"]
        TF_cond["cond: Conditioning audio"]
        TF_text["text: Text tokens"]
        TF_time["time: Timestep"]
        
        TF_time --> TF_time_embed["TimestepEmbedding(time)<br>Time conditioning"]
        TF_text --> TF_text_embed["TextEmbedding(text)<br>Text processing"]
        TF_x --> TF_input_embed["InputEmbedding(x, cond, text_embed)<br>Input combination"]
        TF_cond --> TF_input_embed
        TF_text_embed --> TF_input_embed
        
        TF_input_embed --> TF_rope["RotaryEmbedding<br>Positional encoding"]
        TF_rope --> TF_blocks["Transformer Blocks<br>(DiTBlock/MMDiTBlock/Attention+FF)"]
        TF_time_embed --> TF_blocks
        
        TF_blocks --> TF_norm["Final Normalization<br>(AdaLayerNorm/RMSNorm)"]
        TF_norm --> TF_proj["Linear Projection<br>proj_out(x)"]
        TF_proj --> TF_output["output: Predicted flow"]
    end
```

Sources: [src/f5_tts/model/cfm.py:82-229](), [src/f5_tts/model/cfm.py:230-303](), [src/f5_tts/model/backbones/dit.py:214-259](), [src/f5_tts/model/backbones/mmdit.py:171-212](), [src/f5_tts/model/backbones/unett.py:210-273]()

### Training Implementation Details

#### Flow Matching Algorithm

The `CFM.forward()` method implements the flow matching training algorithm:

1. **Input Preprocessing** [src/f5_tts/model/cfm.py:238-252]():
   ```python
   # Convert raw audio to mel if needed
   if inp.ndim == 2:
       inp = self.mel_spec(inp)
       inp = inp.permute(0, 2, 1)
   
   # Handle text tokenization
   if isinstance(text, list):
       text = list_str_to_idx(text, self.vocab_char_map)
   ```

2. **Random Span Masking** [src/f5_tts/model/cfm.py:260-266]():
   ```python
   # Generate random span masks for infilling
   frac_lengths = torch.zeros((batch,)).uniform_(*self.frac_lengths_mask)
   rand_span_mask = mask_from_frac_lengths(lens, frac_lengths)
   ```

3. **Flow Interpolation** [src/f5_tts/model/cfm.py:267-283]():
   ```python
   # x1 is target mel, x0 is noise
   x1 = inp
   x0 = torch.randn_like(x1)
   time = torch.rand((batch,))
   
   # Interpolate: φ = (1-t)*x0 + t*x1
   t = time.unsqueeze(-1).unsqueeze(-1)
   φ = (1 - t) * x0 + t * x1
   flow = x1 - x0
   ```

4. **Classifier-Free Guidance Training** [src/f5_tts/model/cfm.py:285-291]():
   ```python
   drop_audio_cond = random() < self.audio_drop_prob
   if random() < self.cond_drop_prob:
       drop_audio_cond = True
       drop_text = True
   ```

Sources: [src/f5_tts/model/cfm.py:230-303]()

### Inference Implementation Details

#### ODE Sampling Process

The `CFM.sample()` method implements neural ODE sampling for generation:

1. **Input Preparation** [src/f5_tts/model/cfm.py:102-152]():
   ```python
   # Convert conditioning audio to mel if needed
   if cond.ndim == 2:
       cond = self.mel_spec(cond)
       cond = cond.permute(0, 2, 1)
   
   # Set up duration and padding
   duration = torch.maximum(
       torch.maximum((text != -1).sum(dim=-1), lens) + 1, duration
   )
   cond = F.pad(cond, (0, 0, 0, max_duration - cond_seq_len), value=0.0)
   ```

2. **ODE Function Definition** [src/f5_tts/model/cfm.py:161-190]():
   ```python
   def fn(t, x):
       # Conditional and unconditional predictions for CFG
       if cfg_strength < 1e-5:
           return self.transformer(x=x, cond=step_cond, text=text, time=t)
       else:
           pred_cfg = self.transformer(x=x, cond=step_cond, text=text, time=t, cfg_infer=True)
           pred, null_pred = torch.chunk(pred_cfg, 2, dim=0)
           return pred + (pred - null_pred) * cfg_strength
   ```

3. **Initial Noise Generation** [src/f5_tts/model/cfm.py:195-200]():
   ```python
   # Generate initial noise for each sequence
   y0 = []
   for dur in duration:
       y0.append(torch.randn(dur, self.num_channels))
   y0 = pad_sequence(y0, padding_value=0, batch_first=True)
   ```

4. **ODE Integration** [src/f5_tts/model/cfm.py:210-228]():
   ```python
   # Solve ODE using torchdiffeq
   if use_epss:
       t = get_epss_timesteps(steps, device=self.device)
   else:
       t = torch.linspace(0, 1, steps + 1)
   
   trajectory = odeint(fn, y0, t, **self.odeint_kwargs)
   sampled = trajectory[-1]
   ```

#### Advanced Sampling Features

- **Empirically Pruned Step Sampling (EPSS)**: Uses predefined timesteps for efficient sampling
- **Sway Sampling**: Applies cosine-based timestep adjustment for improved quality
- **Classifier-Free Guidance**: Combines conditional and unconditional predictions
- **Audio Editing**: Supports mask-based audio editing through `edit_mask` parameter

Sources: [src/f5_tts/model/cfm.py:82-229](), [src/f5_tts/model/utils.py:207-221]()

## Text Processing and Tokenization

The model supports multiple text tokenization methods through utility functions in [src/f5_tts/model/utils.py]():

### Tokenization Methods

| Method | Function | Vocabulary Size | Use Case |
|--------|----------|-----------------|----------|
| **Byte** | `list_str_to_tensor()` | 256 | Universal language support |
| **Character** | `list_str_to_idx()` | Variable | Custom vocabulary files |
| **Pinyin** | `convert_char_to_pinyin()` | Variable | Chinese text processing |

### Implementation Details

#### Byte Tokenization
```python
# UTF-8 byte-level encoding
def list_str_to_tensor(text: list[str], padding_value=-1):
    list_tensors = [torch.tensor([*bytes(t, "UTF-8")]) for t in text]
    return pad_sequence(list_tensors, padding_value=padding_value, batch_first=True)
```

#### Character Tokenization
```python
# Character-level encoding with vocabulary mapping
def list_str_to_idx(text: list[str], vocab_char_map: dict[str, int], padding_value=-1):
    list_idx_tensors = [torch.tensor([vocab_char_map.get(c, 0) for c in t]) for t in text]
    return pad_sequence(list_idx_tensors, padding_value=padding_value, batch_first=True)
```

#### Pinyin Processing
The `convert_char_to_pinyin()` function handles Chinese text conversion:
- Uses `jieba` for text segmentation
- Converts Chinese characters to pinyin with tone marks
- Handles mixed Chinese/English text
- Supports polyphone disambiguation

### Integration with CFM

The CFM model handles text processing in both training and inference:

```python
# In CFM.forward() and CFM.sample()
if isinstance(text, list):
    if exists(self.vocab_char_map):
        text = list_str_to_idx(text, self.vocab_char_map).to(device)
    else:
        text = list_str_to_tensor(text).to(device)
```

Sources: [src/f5_tts/model/utils.py:90-105](), [src/f5_tts/model/utils.py:110-141](), [src/f5_tts/model/utils.py:146-188](), [src/f5_tts/model/cfm.py:118-123](), [src/f5_tts/model/cfm.py:247-252]()

## Key Implementation Features

### ODE Sampling Configuration

The model uses `torchdiffeq` for numerical ODE solving during inference. The solver configuration is specified in `CFM.__init__()`:

```python
# Default ODE solver configuration
odeint_kwargs: dict = dict(
    method="euler"  # Default solver method
    # Optional parameters:
    # atol = 1e-5,    # Absolute tolerance
    # rtol = 1e-5,    # Relative tolerance
)
```

#### Available Solver Methods
- `"euler"`: Euler's method (default, fastest)
- `"midpoint"`: Midpoint method (more accurate)
- `"rk4"`: 4th-order Runge-Kutta
- `"adaptive_heun"`: Adaptive Heun's method
- Other methods available through `torchdiffeq`

#### Empirically Pruned Step Sampling (EPSS)

The `get_epss_timesteps()` function provides optimized timestep schedules for efficient sampling:

```python
# Predefined timesteps for different step counts
predefined_timesteps = {
    5: [0, 2, 4, 8, 16, 32],
    10: [0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32],
    16: [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 20, 24, 28, 32],
}
```

Sources: [src/f5_tts/model/cfm.py:37-43](), [src/f5_tts/model/cfm.py:217-218](), [src/f5_tts/model/utils.py:207-221]()

### Classifier-Free Guidance Implementation

The model implements classifier-free guidance (CFG) for both training and inference to improve generation quality and controllability.

#### Training CFG
During training, the model randomly drops conditioning to learn unconditional generation:

```python
# In CFM.forward()
drop_audio_cond = random() < self.audio_drop_prob  # Default: 0.3
if random() < self.cond_drop_prob:                 # Default: 0.2
    drop_audio_cond = True
    drop_text = True
else:
    drop_text = False
```

#### Inference CFG
During inference, the model combines conditional and unconditional predictions:

```python
# In CFM.sample() ODE function
if cfg_strength < 1e-5:
    # No CFG, use only conditional prediction
    pred = self.transformer(x=x, cond=step_cond, text=text, time=t)
else:
    # CFG: combine conditional and unconditional predictions
    pred_cfg = self.transformer(x=x, cond=step_cond, text=text, time=t, cfg_infer=True)
    pred, null_pred = torch.chunk(pred_cfg, 2, dim=0)
    return pred + (pred - null_pred) * cfg_strength
```

#### CFG in Transformer Backbones
All transformer backbones support CFG through the `cfg_infer` parameter:

- **DiT**: Packs conditional and unconditional inputs: `torch.cat((x_cond, x_uncond), dim=0)`
- **MMDiT**: Handles separate audio and text conditioning
- **UNetT**: Similar to DiT with U-Net specific processing

Sources: [src/f5_tts/model/cfm.py:60-62](), [src/f5_tts/model/cfm.py:166-190](), [src/f5_tts/model/cfm.py:285-291](), [src/f5_tts/model/backbones/dit.py:232-237](), [src/f5_tts/model/backbones/mmdit.py:189-195](), [src/f5_tts/model/backbones/unett.py:228-233]()

### Model Caching and Optimization

The transformer backbones implement caching mechanisms to optimize inference performance:

#### Text Embedding Caching
All backbones cache text embeddings during inference to avoid recomputation:

```python
# In DiT/MMDiT/UNetT.get_input_embed()
if cache:
    if drop_text:
        if self.text_uncond is None:
            self.text_uncond = self.text_embed(text, seq_len, drop_text=True)
        text_embed = self.text_uncond
    else:
        if self.text_cond is None:
            self.text_cond = self.text_embed(text, seq_len, drop_text=False)
        text_embed = self.text_cond
```

#### Cache Management
- `clear_cache()`: Resets cached embeddings between different inference runs
- Separate caches for conditional (`text_cond`) and unconditional (`text_uncond`) embeddings
- Memory-efficient inference for repeated generation with same text

#### Checkpoint Activation Support
The DiT backbone supports gradient checkpointing for memory-efficient training:

```python
# In DiT.__init__()
self.checkpoint_activations = checkpoint_activations

# In DiT.forward()
if self.checkpoint_activations:
    x = torch.utils.checkpoint.checkpoint(
        self.ckpt_wrapper(block), x, t, mask, rope, use_reentrant=False
    )
```

Sources: [src/f5_tts/model/backbones/dit.py:195-213](), [src/f5_tts/model/backbones/mmdit.py:153-169](), [src/f5_tts/model/backbones/unett.py:191-208](), [src/f5_tts/model/backbones/dit.py:247-250]()

## Model Configuration Parameters

### CFM Model Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `transformer` | `nn.Module` | Required | Backbone transformer (DiT/MMDiT/UNetT) |
| `sigma` | `float` | `0.0` | Noise level for conditioning |
| `odeint_kwargs` | `dict` | `{"method": "euler"}` | ODE solver configuration |
| `audio_drop_prob` | `float` | `0.3` | CFG audio conditioning drop probability |
| `cond_drop_prob` | `float` | `0.2` | CFG total conditioning drop probability |
| `num_channels` | `int` | `None` | Number of mel channels (auto-detected) |
| `mel_spec_module` | `nn.Module` | `None` | Custom mel spectrogram module |
| `mel_spec_kwargs` | `dict` | `{}` | Mel spectrogram configuration |
| `frac_lengths_mask` | `tuple` | `(0.7, 1.0)` | Training mask fraction range |
| `vocab_char_map` | `dict` | `None` | Character-to-index mapping |

### Transformer Backbone Parameters

#### Common Parameters (DiT/MMDiT/UNetT)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | `int` | Required | Model dimension |
| `depth` | `int` | `8` | Number of transformer layers |
| `heads` | `int` | `8` | Number of attention heads |
| `dim_head` | `int` | `64` | Dimension per attention head |
| `dropout` | `float` | `0.1` | Dropout rate |
| `ff_mult` | `int` | `4` | Feed-forward expansion factor |
| `mel_dim` | `int` | `100` | Mel spectrogram dimension |
| `text_num_embeds` | `int` | `256` | Text vocabulary size |
| `text_dim` | `int` | `None` | Text embedding dimension |
| `text_mask_padding` | `bool` | `True` | Mask padding tokens |
| `qk_norm` | `bool` | `None` | Query-key normalization |

#### Backbone-Specific Parameters

**DiT Additional Parameters:**
- `conv_layers`: Number of ConvNeXt V2 layers for text processing
- `pe_attn_head`: Positional encoding attention heads
- `attn_backend`: Attention implementation (`"torch"` or `"flash_attn"`)
- `attn_mask_enabled`: Enable attention masking
- `long_skip_connection`: Add long skip connections
- `checkpoint_activations`: Enable gradient checkpointing

**UNetT Additional Parameters:**
- `skip_connect_type`: Skip connection type (`"add"`, `"concat"`, `"none"`)

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/backbones/dit.py:103-123](), [src/f5_tts/model/backbones/mmdit.py:85-98](), [src/f5_tts/model/backbones/unett.py:107-124]()

## Relation to Other System Components

The Core Model Architecture interfaces with other system components:

1. **Training System**:
   - Provides the model structure for training pipelines
   - Loads and saves model checkpoints

2. **Inference System**:
   - Provides the generation capabilities
   - Interfaces with CLI, web UI, and API components

3. **Vocoder Integration**:
   - Connects with Vocos and BigVGAN vocoders
   - Converts model outputs (mel spectrograms) to audio

For details about these connections, see the respective wiki pages.

---

